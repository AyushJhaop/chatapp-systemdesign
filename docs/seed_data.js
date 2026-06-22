// MongoDB Seed Data for ChatFlow
// This script is automatically executed when MongoDB container starts
// Location: /docker-entrypoint-initdb.d/seed_data.js

// Switch to chatflow database
db = db.getSiblingDB('chatflow');

print('🌱 Seeding ChatFlow database...');

// Create collections with validation
db.createCollection('users', {
  validator: {
    $jsonSchema: {
      bsonType: 'object',
      required: ['email', 'username', 'hashed_password'],
      properties: {
        email: {
          bsonType: 'string',
          description: 'must be a string and is required'
        },
        username: {
          bsonType: 'string',
          description: 'must be a string and is required'
        },
        hashed_password: {
          bsonType: 'string',
          description: 'must be a string and is required'
        }
      }
    }
  }
});

db.createCollection('chats');
db.createCollection('messages');
db.createCollection('files');

// Create indexes for performance
print('📊 Creating indexes...');

// Users indexes
db.users.createIndex({ email: 1 }, { unique: true });
db.users.createIndex({ username: 1 });
db.users.createIndex({ last_seen: -1 });

// Chats indexes
db.chats.createIndex({ participant_ids: 1 });
db.chats.createIndex({ updated_at: -1 });

// Messages indexes
db.messages.createIndex({ chat_id: 1 });
db.messages.createIndex({ sender_id: 1 });
db.messages.createIndex({ created_at: -1 });
db.messages.createIndex({ chat_id: 1, created_at: -1 });

// Files indexes
db.files.createIndex({ uploaded_by: 1 });
db.files.createIndex({ created_at: -1 });

print('✅ Database seeded successfully!');
print('');
print('📝 Collections created:');
print('   - users');
print('   - chats');
print('   - messages');
print('   - files');
print('');
print('🔍 Indexes created for optimal query performance');
print('');
print('🚀 ChatFlow database is ready to use!');
