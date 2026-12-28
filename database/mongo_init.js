// PROP CROP — MongoDB Database & Index Initialization Script
// Run with: mongosh < database/mongo_init.js

const dbName = "prop_crop";
const propDb = db.getSiblingDB(dbName);

const collections = [
  "farmers",
  "soil_reports",
  "diagnoses",
  "chat_messages",
  "market_prices",
  "govt_schemes",
];

collections.forEach((name) => {
  if (!propDb.getCollectionNames().includes(name)) {
    propDb.createCollection(name);
  }
});

propDb.farmers.createIndex({ email: 1 }, { unique: true });
propDb.soil_reports.createIndex({ farmer_id: 1, created_at: -1 });
propDb.diagnoses.createIndex({ farmer_id: 1, created_at: -1 });
propDb.chat_messages.createIndex({ farmer_id: 1, created_at: 1 });
propDb.market_prices.createIndex({ crop_name: 1 });
propDb.govt_schemes.createIndex({ category: 1 });

print("Initialized MongoDB database: " + dbName);
