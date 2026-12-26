import fs from "fs";
import path from "path";
import { neon, type NeonQueryFunction } from "@neondatabase/serverless";
import { readDb, writeDb } from "./db";
import type {
  ContactMessage,
  Coupon,
  DatabaseSchema,
  Order,
  OrderStatus,
  Product,
  SiteSettings,
  User,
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
        CREATE TABLE IF NOT EXISTS contact_messages (
          id TEXT PRIMARY KEY,
          data JSONB NOT NULL,
          created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        )
      `;
      await sql`
        CREATE INDEX IF NOT EXISTS idx_contact_messages_created_at ON contact_messages (created_at DESC)
      `;

      const kvRows = (await sql`
        SELECT key FROM app_kv WHERE key IN ('seeded_users', 'seeded_coupons', 'admin_pw_sync_20261226')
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

      if (!seededKeys.has("admin_pw_sync_20261226")) {
        for (const u of baseDb.users.filter((usr) => usr.role === "admin")) {
          await sql`
            INSERT INTO users (id, email, data, created_at)
            VALUES (
              ${u.id},
              ${u.email.toLowerCase()},
              ${JSON.stringify(u)}::jsonb,
              ${u.createdAt || new Date().toISOString()}::timestamptz
            )
            ON CONFLICT (id) DO UPDATE SET
              email = EXCLUDED.email,
              data = EXCLUDED.data
          `;
        }
        await sql`
          INSERT INTO app_kv (key, value)
          VALUES ('admin_pw_sync_20261226', 'true'::jsonb)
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

export async function getSettingsAsync(): Promise<SiteSettings> {
  const base = readDb().settings;
  if (!isPostgresConfigured()) {
    return base;
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT value FROM app_kv WHERE key = 'settings' LIMIT 1
  `) as { value: unknown }[];
  if (rows.length === 0) return base;
  const stored = parseJsonb<Partial<SiteSettings>>(rows[0].value);
  return {
    ...base,
    ...stored,
    smtp: {
      ...base.smtp,
      ...(stored.smtp || {}),
    },
    whatsappApi:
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
        : undefined,
  };
}

export async function saveSettingsAsync(
  settings: SiteSettings
): Promise<SiteSettings> {
  if (!isPostgresConfigured()) {
    const db = cloneDb();
    db.settings = settings;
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

// ---------------- Contact Messages ----------------

export async function getContactMessagesAsync(): Promise<ContactMessage[]> {
  if (!isPostgresConfigured()) {
    try {
      const dir = path.join(process.cwd(), "data", "contact-logs");
      if (!fs.existsSync(dir)) return [];
      const files = fs.readdirSync(dir).filter((f) => f.endsWith(".json"));
      const items: ContactMessage[] = [];
      for (const file of files) {
        try {
          const raw = fs.readFileSync(path.join(dir, file), "utf-8");
          const parsed = JSON.parse(raw) as ContactMessage;
          if (parsed && parsed.id) items.push(parsed);
        } catch {
          // skip corrupted file
        }
      }
      return items.sort(
        (a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
      );
    } catch {
      return [];
    }
  }
  const sql = await ensureTables();
  const rows = (await sql`
    SELECT data FROM contact_messages ORDER BY created_at DESC
  `) as { data: unknown }[];
  return rows.map((r) => parseJsonb<ContactMessage>(r.data));
}

export async function insertContactMessageAsync(msg: ContactMessage): Promise<void> {
  if (!isPostgresConfigured()) {
    const logDir = path.join(process.cwd(), "data", "contact-logs");
    fs.mkdirSync(logDir, { recursive: true });
    fs.writeFileSync(
      path.join(logDir, `${msg.id}.json`),
      JSON.stringify(msg, null, 2),
      "utf-8"
    );
    return;
  }
  const sql = await ensureTables();
  await sql`
    INSERT INTO contact_messages (id, data, created_at)
    VALUES (
      ${msg.id},
      ${JSON.stringify(msg)}::jsonb,
      ${msg.createdAt || new Date().toISOString()}::timestamptz
    )
    ON CONFLICT (id) DO UPDATE SET data = EXCLUDED.data
  `;
}

export async function deleteContactMessageAsync(id: string): Promise<void> {
  if (!isPostgresConfigured()) {
    const filePath = path.join(process.cwd(), "data", "contact-logs", `${id}.json`);
    if (fs.existsSync(filePath)) {
      fs.unlinkSync(filePath);
    }
    return;
  }
  const sql = await ensureTables();
  await sql`DELETE FROM contact_messages WHERE id = ${id}`;
}
