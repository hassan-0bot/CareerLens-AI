PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY, identity_key TEXT UNIQUE NOT NULL, expires TEXT NOT NULL, payload TEXT NOT NULL, text_hash TEXT NOT NULL, embedding BLOB NOT NULL);
CREATE INDEX IF NOT EXISTS jobs_expiry ON jobs(expires);
CREATE TABLE IF NOT EXISTS skills(name TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS requirements(job TEXT REFERENCES jobs(id), skill TEXT REFERENCES skills(name), mandatory INTEGER NOT NULL CHECK(mandatory IN (0,1)), PRIMARY KEY(job,skill));
CREATE INDEX IF NOT EXISTS requirements_skill ON requirements(skill,job);
CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, profile TEXT NOT NULL, filters TEXT NOT NULL DEFAULT '{}', recent TEXT NOT NULL DEFAULT '[]');
CREATE TABLE IF NOT EXISTS saved(session TEXT REFERENCES sessions(id),job TEXT REFERENCES jobs(id), PRIMARY KEY(session,job));
CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY,session TEXT REFERENCES sessions(id),role TEXT NOT NULL,content TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS message_session ON messages(session,id);

CREATE TABLE IF NOT EXISTS metadata(key TEXT PRIMARY KEY,value TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS feedback(
    session TEXT REFERENCES sessions(id),
    job TEXT REFERENCES jobs(id),
    useful INTEGER NOT NULL CHECK(useful IN (0,1)),
    PRIMARY KEY(session,job)
);
