// database.js — sql.js initialization and data loading

let db = null;
let SQL = null;

const SCHEMAS = {
  ecommerce: {
    customers: [
      { name: 'customer_id', type: 'INTEGER', pk: true },
      { name: 'first_name', type: 'TEXT' },
      { name: 'last_name', type: 'TEXT' },
      { name: 'email', type: 'TEXT' },
      { name: 'signup_date', type: 'TEXT' },
      { name: 'country', type: 'TEXT' },
      { name: 'segment', type: 'TEXT' }
    ],
    products: [
      { name: 'product_id', type: 'INTEGER', pk: true },
      { name: 'product_name', type: 'TEXT' },
      { name: 'category', type: 'TEXT' },
      { name: 'subcategory', type: 'TEXT' },
      { name: 'price', type: 'REAL' },
      { name: 'cost', type: 'REAL' },
      { name: 'supplier', type: 'TEXT' }
    ],
    orders: [
      { name: 'order_id', type: 'INTEGER', pk: true },
      { name: 'customer_id', type: 'INTEGER', fk: 'customers.customer_id' },
      { name: 'order_date', type: 'TEXT' },
      { name: 'status', type: 'TEXT' },
      { name: 'shipping_method', type: 'TEXT' },
      { name: 'total_amount', type: 'REAL' }
    ],
    order_items: [
      { name: 'item_id', type: 'INTEGER', pk: true },
      { name: 'order_id', type: 'INTEGER', fk: 'orders.order_id' },
      { name: 'product_id', type: 'INTEGER', fk: 'products.product_id' },
      { name: 'quantity', type: 'INTEGER' },
      { name: 'unit_price', type: 'REAL' },
      { name: 'discount_pct', type: 'REAL' }
    ],
    reviews: [
      { name: 'review_id', type: 'INTEGER', pk: true },
      { name: 'product_id', type: 'INTEGER', fk: 'products.product_id' },
      { name: 'customer_id', type: 'INTEGER', fk: 'customers.customer_id' },
      { name: 'rating', type: 'INTEGER' },
      { name: 'review_text', type: 'TEXT' },
      { name: 'review_date', type: 'TEXT' }
    ]
  },
  claims: {
    employer_groups: [
      { name: 'group_id', type: 'INTEGER', pk: true },
      { name: 'group_name', type: 'TEXT' },
      { name: 'industry', type: 'TEXT' },
      { name: 'state', type: 'TEXT' },
      { name: 'effective_date', type: 'TEXT' },
      { name: 'funding_type', type: 'TEXT' }
    ],
    plans: [
      { name: 'plan_id', type: 'INTEGER', pk: true },
      { name: 'plan_name', type: 'TEXT' },
      { name: 'plan_type', type: 'TEXT' },
      { name: 'deductible', type: 'REAL' },
      { name: 'out_of_pocket_max', type: 'REAL' },
      { name: 'monthly_premium', type: 'REAL' }
    ],
    members: [
      { name: 'member_id', type: 'INTEGER', pk: true },
      { name: 'subscriber_id', type: 'INTEGER', fk: 'members.member_id' },
      { name: 'first_name', type: 'TEXT' },
      { name: 'last_name', type: 'TEXT' },
      { name: 'date_of_birth', type: 'TEXT' },
      { name: 'gender', type: 'TEXT' },
      { name: 'relationship', type: 'TEXT' },
      { name: 'state', type: 'TEXT' },
      { name: 'group_id', type: 'INTEGER', fk: 'employer_groups.group_id' },
      { name: 'plan_id', type: 'INTEGER', fk: 'plans.plan_id' },
      { name: 'coverage_start', type: 'TEXT' },
      { name: 'coverage_end', type: 'TEXT' }
    ],
    providers: [
      { name: 'provider_id', type: 'INTEGER', pk: true },
      { name: 'provider_name', type: 'TEXT' },
      { name: 'specialty', type: 'TEXT' },
      { name: 'state', type: 'TEXT' },
      { name: 'network_status', type: 'TEXT' }
    ],
    claims: [
      { name: 'claim_id', type: 'INTEGER', pk: true },
      { name: 'member_id', type: 'INTEGER', fk: 'members.member_id' },
      { name: 'provider_id', type: 'INTEGER', fk: 'providers.provider_id' },
      { name: 'claim_type', type: 'TEXT' },
      { name: 'diagnosis_code', type: 'TEXT' },
      { name: 'diagnosis', type: 'TEXT' },
      { name: 'service_date', type: 'TEXT' },
      { name: 'received_date', type: 'TEXT' },
      { name: 'processed_date', type: 'TEXT' },
      { name: 'status', type: 'TEXT' },
      { name: 'denial_reason', type: 'TEXT' },
      { name: 'billed_amount', type: 'REAL' },
      { name: 'allowed_amount', type: 'REAL' },
      { name: 'paid_amount', type: 'REAL' },
      { name: 'member_amount', type: 'REAL' }
    ],
    claim_lines: [
      { name: 'line_id', type: 'INTEGER', pk: true },
      { name: 'claim_id', type: 'INTEGER', fk: 'claims.claim_id' },
      { name: 'line_number', type: 'INTEGER' },
      { name: 'service_code', type: 'TEXT' },
      { name: 'service_category', type: 'TEXT' },
      { name: 'units', type: 'INTEGER' },
      { name: 'billed_amount', type: 'REAL' },
      { name: 'allowed_amount', type: 'REAL' },
      { name: 'paid_amount', type: 'REAL' },
      { name: 'member_amount', type: 'REAL' }
    ]
  }
};

async function initDatabase() {
  // Download the engine ourselves: if sql.js's own download fails, it hangs instead of reporting an error
  const engine = await fetch('https://cdnjs.cloudflare.com/ajax/libs/sql.js/1.10.3/sql-wasm.wasm');
  if (!engine.ok) throw new Error('Failed to load database engine');

  SQL = await initSqlJs({ wasmBinary: await engine.arrayBuffer() });
  await loadDataset('ecommerce');
  console.log('Database initialized');
  return db;
}

async function loadDataset(datasetName) {
  // Download first, so the current database still works if this fails
  const response = await fetch(`data/${datasetName}.sql`);
  if (!response.ok) throw new Error(`Failed to load dataset: ${datasetName}`);
  const sql = await response.text();

  if (db) db.close();
  db = new SQL.Database();
  // One transaction: much faster than committing every INSERT separately
  db.run('BEGIN');
  db.run(sql);
  db.run('COMMIT');

  console.log(`Loaded dataset: ${datasetName}`);
  return db;
}

function getDb() { return db; }
function getSchema(datasetName) { return SCHEMAS[datasetName] || {}; }

window.DB = { initDatabase, loadDataset, getDb, getSchema, SCHEMAS };