import { neon, type NeonQueryFunction } from "@neondatabase/serverless";
import { readDb, writeDb } from "./db";
import type {
  Coupon,
  DatabaseSchema,
  Order,
  OrderStatus,
  Product,
  SiteSettings,
  User,
  WhatsappBotSession,
  WhatsappSettings,
} from "./types";

function getConnectionString(): string {
  return process.env.DATABASE_URL || process.env.POSTGRES_URL || "";
}

export function isPostgresConfigured(): boolean {
  return Boolean(getConnectionString());
}

export function getStorageStatus(): {
  mode: "postgres" | "local-json";
  warning: string | null;
} {
  if (isPostgresConfigured()) {
    return { mode: "postgres", warning: null };
  }
  if (process.env.VERCEL === "1") {
    return {
      mode: "local-json",
      warning:
        "Kalıcı veritabanı (Neon Postgres / DATABASE_URL) bağlı değil! Vercel üzerinde dosya sistemi geçici olduğu için yeni siparişler, üyeler ve admin değişiklikleri bir sonraki deploy veya sunucu yenilemesinde silinir. Lütfen Vercel panelinden Neon Postgres bağlayıp DATABASE_URL ortam değişkenini ekleyin.",
    };
  }
  return { mode: "local-json", warning: null };
}

let sqlClient: NeonQueryFunction<false, false> | null = null;

function getSql(): NeonQueryFunction<false, false> {
  if (!sqlClient) {
    const conn = getConnectionString();
    if (!conn) {
      throw new Error("DATABASE_URL or POSTGRES_URL is not configured.");
    }
    sqlClient = neon(conn);
  }
  return sqlClient;
}

let initPromise: Promise<void> | null = null;

async function ensureTables(): Promise<NeonQueryFunction<false, false>> {
  const sql = getSql();
  if (!initPromise) {
    initPromise = (async () => {
      await sql`
        CREATE TABLE IF NOT EXISTS orders (
          id TEXT PRIMARY KEY,
          data JSONB NOT NULL,
          created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;
      await sql`
        CREATE INDEX IF NOT EXISTS idx_orders_created_at ON orders (created_at DESC)
      `;
      await sql`
        CREATE TABLE IF NOT EXISTS users (
          id TEXT PRIMARY KEY,
          email TEXT UNIQUE NOT NULL,
          data JSONB NOT NULL,
          created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;
      await sql`
        CREATE TABLE IF NOT EXISTS coupons (
          code TEXT PRIMARY KEY,
          data JSONB NOT NULL,
          updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;
      await sql`
        CREATE TABLE IF NOT EXISTS product_overrides (
          id INTEGER PRIMARY KEY,
          data JSONB,
          deleted BOOLEAN NOT NULL DEFAULT FALSE,
          updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;
      await sql`
        CREATE TABLE IF NOT EXISTS app_kv (
          key TEXT PRIMARY KEY,
          value JSONB NOT NULL,
          updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;
      await sql`
        CREATE TABLE IF NOT EXISTS whatsapp_sessions (
          chat_id TEXT PRIMARY KEY,
          data JSONB NOT NULL,
          updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;

      const kvRows = (await sql`
        SELECT key FROM app_kv WHERE key IN ('seeded_users', 'seeded_coupons', 'seeded_coupon_digi100', 'removed_demo_musteri')
      `) as { key: string }[];
      const seededKeys = new Set(kvRows.map((r) => r.key));
      const baseDb = readDb();

      if (!seededKeys.has("seeded_users")) {
        for (const u of baseDb.users) {
          await sql`
            INSERT INTO users (id, email, data, created_at)
            VALUES (
              ${u.id},
              ${u.email.toLowerCase()},
              ${JSON.stringify(u)}::jsonb,
              ${u.createdAt || new Date().toISOString()}::timestamptz
            )
            ON CONFLICT (id) DO NOTHING
          `;
        }
        await sql`
          INSERT INTO app_kv (key, value)
          VALUES ('seeded_users', 'true'::jsonb)
          ON CONFLICT (key) DO NOTHING
        `;
      }

      if (!seededKeys.has("seeded_coupons")) {
        for (const c of baseDb.coupons) {
          const code = c.code.trim().toUpperCase();
          await sql`
            INSERT INTO coupons (code, data)
            VALUES (${code}, ${JSON.stringify({ ...c, code })}::jsonb)
            ON CONFLICT (code) DO NOTHING
          `;
        }
        await sql`
          INSERT INTO app_kv (key, value)
          VALUES ('seeded_coupons', 'true'::jsonb)
          ON CONFLICT (key) DO NOTHING
        `;
      }

      if (!seededKeys.has("seeded_coupon_digi100")) {
        const digi100 = baseDb.coupons.find(
          (c) => c.code.trim().toUpperCase() === "DIGI100"
        );
        if (digi100) {
          const code = digi100.code.trim().toUpperCase();
          await sql`
            INSERT INTO coupons (code, data)
            VALUES (${code}, ${JSON.stringify({ ...digi100, code })}::jsonb)
            ON CONFLICT (code) DO NOTHING
          `;
        }
        await sql`
          INSERT INTO app_kv (key, value)
          VALUES ('seeded_coupon_digi100', 'true'::jsonb)
          ON CONFLICT (key) DO NOTHING
        `;
      }

      if (!seededKeys.has("removed_demo_musteri")) {
        await sql`
          DELETE FROM users WHERE LOWER(email) = 'musteri@digiguvenlik.company'
        `;
        await sql`
          INSERT INTO app_kv (key, value)
          VALUES ('removed_demo_musteri', 'true'::jsonb)
          ON CONFLICT (key) DO NOTHING
        `;
      }
    })().catch((err) => {
      initPromise = null;
      throw err;
    });
  }
  await initPromise;
  return sql;
}

function parseJsonb<T>(val: unknown): T {
  if (typeof val === "string") {
    return JSON.parse(val) as T;
  }
  return val as T;
}

function cloneDb(): DatabaseSchema {
  return structuredClone(readDb());
}

// ---------------- Orders ----------------

export async function getOrdersAsync(): Promise<Order[]> {
  if (!isPostgresConfigured()) {
    return [...readDb().orders];
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM orders ORDER BY created_at DESC
  `) as { data: unknown }[];
  return rows.map((r) => parseJsonb<Order>(r.data));
}

export async function insertOrderAsync(order: Order): Promise<void> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.orders.unshift(order);
    writeDb(db);
    return;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO orders (id, data, created_at)
    VALUES (
      ${order.id},
      ${JSON.stringify(order)}::jsonb,
      ${order.createdAt || new Date().toISOString()}::timestamptz
    )
    ON CONFLICT (id) DO UPDATE SET data = EXCLUDED.data
  `;
}

export async function updateOrderAsync(
  orderId: string,
  patch: { status?: OrderStatus; trackingNumber?: string }
): Promise<Order | null> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    const idx = db.orders.findIndex((o) => o.id === orderId);
    if (idx === -1) return null;
    if (patch.status) db.orders[idx].status = patch.status;
    if (patch.trackingNumber !== undefined) {
      db.orders[idx].trackingNumber = patch.trackingNumber;
    }
    writeDb(db);
    return db.orders[idx];
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM orders WHERE id = ${orderId} LIMIT 1
  `) as { data: unknown }[];
  if (rows.length === 0) return null;
  const order = parseJsonb<Order>(rows[0].data);
  if (patch.status) order.status = patch.status;
  if (patch.trackingNumber !== undefined) {
    order.trackingNumber = patch.trackingNumber;
  }
  await sql`
    UPDATE orders SET data = ${JSON.stringify(order)}::jsonb WHERE id = ${orderId}
  `;
  return order;
}

export async function deleteOrderAsync(orderId: string): Promise<void> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.orders = db.orders.filter((o) => o.id !== orderId);
    writeDb(db);
    return;
  }
  const sql = await ensureTables();
  await sql`DELETE FROM orders WHERE id = ${orderId}`;
}

// ---------------- Users ----------------

export async function getUsersAsync(): Promise<User[]> {
  if (!isPostgresConfigured()) {
    return [...readDb().users];
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM users ORDER BY created_at ASC
  `) as { data: unknown }[];
  return rows.map((r) => parseJsonb<User>(r.data));
}

export async function findUserByIdAsync(id: string): Promise<User | null> {
  if (!isPostgresConfigured()) {
    return readDb().users.find((u) => u.id === id) || null;
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM users WHERE id = ${id} LIMIT 1
  `) as { data: unknown }[];
  return rows.length > 0 ? parseJsonb<User>(rows[0].data) : null;
}

export async function findUserByEmailAsync(email: string): Promise<User | null> {
  const normalized = email.trim().toLowerCase();
  if (!isPostgresConfigured()) {
    return readDb().users.find((u) => u.email.toLowerCase() === normalized) || null;
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM users WHERE LOWER(email) = ${normalized} LIMIT 1
  `) as { data: unknown }[];
  return rows.length > 0 ? parseJsonb<User>(rows[0].data) : null;
}

export async function insertUserAsync(user: User): Promise<void> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.users.push(user);
    writeDb(db);
    return;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO users (id, email, data, created_at)
    VALUES (
      ${user.id},
      ${user.email.toLowerCase()},
      ${JSON.stringify(user)}::jsonb,
      ${user.createdAt || new Date().toISOString()}::timestamptz
    )
  `;
}

export async function updateUserAsync(user: User): Promise<void> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    const idx = db.users.findIndex((u) => u.id === user.id);
    if (idx !== -1) {
      db.users[idx] = user;
      writeDb(db);
    }
    return;
  }
  const sql = await ensureTables();
  await sql`
    UPDATE users
    SET email = ${user.email.toLowerCase()}, data = ${JSON.stringify(user)}::jsonb
    WHERE id = ${user.id}
  `;
}

// ---------------- Coupons ----------------

export async function getCouponsAsync(): Promise<Coupon[]> {
  if (!isPostgresConfigured()) {
    return [...readDb().coupons];
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM coupons ORDER BY updated_at DESC
  `) as { data: unknown }[];
  return rows.map((r) => parseJsonb<Coupon>(r.data));
}

export async function upsertCouponAsync(coupon: Coupon): Promise<Coupon[]> {
  const normalized: Coupon = {
    ...coupon,
    code: coupon.code.trim().toUpperCase(),
  };
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.coupons = db.coupons.filter(
      (c) => c.code.toUpperCase() !== normalized.code
    );
    db.coupons.unshift(normalized);
    writeDb(db);
    return db.coupons;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO coupons (code, data, updated_at)
    VALUES (${normalized.code}, ${JSON.stringify(normalized)}::jsonb, NOW())
    ON CONFLICT (code) DO UPDATE
    SET data = EXCLUDED.data, updated_at = NOW()
  `;
  return getCouponsAsync();
}

export async function deleteCouponAsync(code: string): Promise<Coupon[]> {
  const clean = code.trim().toUpperCase();
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.coupons = db.coupons.filter((c) => c.code.toUpperCase() !== clean);
    writeDb(db);
    return db.coupons;
  }
  const sql = await ensureTables();
  await sql`DELETE FROM coupons WHERE UPPER(code) = ${clean}`;
  return getCouponsAsync();
}

// ---------------- Settings ----------------

function overlayWhatsappEnv(wa?: WhatsappSettings): WhatsappSettings | undefined {
  const envUrl = (process.env.GREEN_API_URL || "").trim();
  const envInstance = (process.env.GREEN_API_ID_INSTANCE || "").trim();
  const envToken = (process.env.GREEN_API_TOKEN_INSTANCE || "").trim();
  const envAdminPhone = (process.env.GREEN_API_ADMIN_PHONE || "").trim();
  const envEnabledRaw = process.env.GREEN_API_ENABLED?.trim().toLowerCase();
  const hasEnvEnabled =
    envEnabledRaw === "true" ||
    envEnabledRaw === "1" ||
    envEnabledRaw === "false" ||
    envEnabledRaw === "0";
  const hasAnyEnv = Boolean(
    envUrl || envInstance || envToken || envAdminPhone || hasEnvEnabled
  );

  if (!wa && !hasAnyEnv) return undefined;

  return {
    enabled: hasEnvEnabled
      ? envEnabledRaw === "true" || envEnabledRaw === "1"
      : wa?.enabled ?? false,
    apiUrl: envUrl || wa?.apiUrl || "",
    idInstance: envInstance || wa?.idInstance || "",
    apiTokenInstance: envToken || wa?.apiTokenInstance || "",
    notifyCustomer: wa?.notifyCustomer ?? true,
    notifyAdmin: wa?.notifyAdmin ?? true,
    adminPhone: envAdminPhone || wa?.adminPhone || "",
  };
}

export async function getSettingsAsync(): Promise<SiteSettings> {
  const base = readDb().settings;
  if (!isPostgresConfigured()) {
    return {
      ...base,
      whatsappApi: overlayWhatsappEnv(base.whatsappApi),
    };
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT value FROM app_kv WHERE key = 'settings' LIMIT 1
  `) as { value: unknown }[];
  if (rows.length === 0) {
    return {
      ...base,
      whatsappApi: overlayWhatsappEnv(base.whatsappApi),
    };
  }
  const stored = parseJsonb<Partial<SiteSettings>>(rows[0].value);
  const mergedWhatsapp =
    base.whatsappApi || stored.whatsappApi
      ? {
          enabled: false,
          apiUrl: "",
          idInstance: "",
          apiTokenInstance: "",
          notifyCustomer: true,
          notifyAdmin: true,
          adminPhone: "",
          ...(base.whatsappApi || {}),
          ...(stored.whatsappApi || {}),
        }
      : undefined;
  return {
    ...base,
    ...stored,
    smtp: {
      ...base.smtp,
      ...(stored.smtp || {}),
    },
    whatsappApi: overlayWhatsappEnv(mergedWhatsapp),
  };
}

export async function saveSettingsAsync(
  settings: SiteSettings
): Promise<SiteSettings> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.settings = {
      ...settings,
      smtp: {
        ...settings.smtp,
        user: "",
        pass: "",
      },
      whatsappApi: {
        enabled: false,
        apiUrl: "",
        idInstance: "",
        apiTokenInstance: "",
        notifyCustomer: settings.whatsappApi?.notifyCustomer ?? true,
        notifyAdmin: settings.whatsappApi?.notifyAdmin ?? true,
        adminPhone: "",
      },
    };
    writeDb(db);
    return settings;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO app_kv (key, value, updated_at)
    VALUES ('settings', ${JSON.stringify(settings)}::jsonb, NOW())
    ON CONFLICT (key) DO UPDATE
    SET value = EXCLUDED.value, updated_at = NOW()
  `;
  return settings;
}

// ---------------- Products (Base catalog + persistent overrides) ----------------

export async function getProductsAsync(): Promise<Product[]> {
  const baseProducts = readDb().products;
  if (!isPostgresConfigured()) {
    return [...baseProducts];
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT id, data, deleted FROM product_overrides ORDER BY updated_at DESC
  `) as { id: number; data: unknown; deleted: boolean }[];

  if (rows.length === 0) {
    return [...baseProducts];
  }

  const overrideMap = new Map<
    number,
    { data: Product | null; deleted: boolean }
  >();
  for (const r of rows) {
    overrideMap.set(Number(r.id), {
      data: r.data ? parseJsonb<Product>(r.data) : null,
      deleted: Boolean(r.deleted),
    });
  }

  const baseIds = new Set(baseProducts.map((p) => p.id));
  const addedProducts: Product[] = [];
  for (const r of rows) {
    const id = Number(r.id);
    if (!baseIds.has(id) && !r.deleted && r.data) {
      addedProducts.push(parseJsonb<Product>(r.data));
    }
  }

  const mergedBase: Product[] = [];
  for (const p of baseProducts) {
    const ov = overrideMap.get(p.id);
    if (ov) {
      if (ov.deleted) continue;
      if (ov.data) {
        mergedBase.push(ov.data);
        continue;
      }
    }
    mergedBase.push(p);
  }

  return [...addedProducts, ...mergedBase];
}

export async function upsertProductAsync(product: Product): Promise<void> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    const idx = db.products.findIndex((p) => p.id === product.id);
    if (idx !== -1) {
      db.products[idx] = product;
    } else {
      db.products.unshift(product);
    }
    writeDb(db);
    return;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO product_overrides (id, data, deleted, updated_at)
    VALUES (${product.id}, ${JSON.stringify(product)}::jsonb, FALSE, NOW())
    ON CONFLICT (id) DO UPDATE
    SET data = EXCLUDED.data, deleted = FALSE, updated_at = NOW()
  `;
}

export async function deleteProductAsync(productId: number): Promise<void> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.products = db.products.filter((p) => p.id !== productId);
    writeDb(db);
    return;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO product_overrides (id, data, deleted, updated_at)
    VALUES (${productId}, NULL, TRUE, NOW())
    ON CONFLICT (id) DO UPDATE
    SET data = NULL, deleted = TRUE, updated_at = NOW()
  `;
}

export async function deductProductStockAsync(
  deductions: { productId: number; qty: number }[]
): Promise<void> {
  if (deductions.length === 0) return;
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    for (const d of deductions) {
      const p = db.products.find((item) => item.id === d.productId);
      if (p) {
        p.stock = Math.max(0, p.stock - d.qty);
      }
    }
    writeDb(db);
    return;
  }

  const products = await getProductsAsync();
  const productMap = new Map(products.map((p) => [p.id, p]));
  for (const d of deductions) {
    const prod = productMap.get(d.productId);
    if (prod) {
      const updated: Product = {
        ...prod,
        stock: Math.max(0, prod.stock - d.qty),
      };
      productMap.set(d.productId, updated);
      await upsertProductAsync(updated);
    }
  }
}

// ---------------- WhatsApp AI Bot Sessions ----------------

const localWhatsappSessions = new Map<string, WhatsappBotSession>();

export async function getWhatsappSessionAsync(
  chatId: string
): Promise<WhatsappBotSession | null> {
  if (!isPostgresConfigured()) {
    return localWhatsappSessions.get(chatId) || null;
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM whatsapp_sessions WHERE chat_id = ${chatId} LIMIT 1
  `) as { data: unknown }[];
  if (rows.length === 0) return null;
  return parseJsonb<WhatsappBotSession>(rows[0].data);
}

export async function saveWhatsappSessionAsync(
  chatId: string,
  session: WhatsappBotSession
): Promise<void> {
  if (!isPostgresConfigured()) {
    localWhatsappSessions.set(chatId, session);
    return;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO whatsapp_sessions (chat_id, data, updated_at)
    VALUES (${chatId}, ${JSON.stringify(session)}::jsonb, NOW())
    ON CONFLICT (chat_id) DO UPDATE
    SET data = EXCLUDED.data, updated_at = NOW()
  `;
}

export async function deleteWhatsappSessionAsync(chatId: string): Promise<void> {
  if (!isPostgresConfigured()) {
    localWhatsappSessions.delete(chatId);
    return;
  }
  const sql = await ensureTables();
  await sql`DELETE FROM whatsapp_sessions WHERE chat_id = ${chatId}`;
}
