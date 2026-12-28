CREATE SCHEMA IF NOT EXISTS repair;
SET search_path TO repair;
CREATE TABLE IF NOT EXISTS customers(id int PRIMARY KEY, name text NOT NULL, do_not_call boolean NOT NULL);
CREATE TABLE IF NOT EXISTS technicians(id int PRIMARY KEY,name text NOT NULL);
CREATE TABLE IF NOT EXISTS visits(day date, customer int REFERENCES customers, original_slot text, status text, PRIMARY KEY(day,customer));
CREATE TABLE IF NOT EXISTS waiting_list(day date, customer int, position int, PRIMARY KEY(day,position), FOREIGN KEY(day,customer) REFERENCES visits);
CREATE TABLE IF NOT EXISTS responses(day date, customer int, key_pressed text, reply text, question text, PRIMARY KEY(day,customer), FOREIGN KEY(day,customer) REFERENCES visits);
CREATE TABLE IF NOT EXISTS schedule(day date, technician int REFERENCES technicians, slot text CHECK(slot IN ('09','11','14','16')), customer int NOT NULL, PRIMARY KEY(day,technician,slot), UNIQUE(day,customer), FOREIGN KEY(day,customer) REFERENCES visits);
