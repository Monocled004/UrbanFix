db = db.getSiblingDB('urbanfix');
db.createUser({
  user: 'urbanfix',
  //pwd: '',
  roles: [{ role: 'readWrite', db: 'urbanfix' }]
});