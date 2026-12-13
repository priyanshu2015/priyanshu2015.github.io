#!/usr/bin/env node
/**
 * Packages each content/skills/<slug>/ folder as public/skills/<slug>.zip.
 * Uses Node alone so builds do not depend on a system `zip` executable.
 */
import fs from "node:fs";
import path from "node:path";
import { deflateRawSync } from "node:zlib";

const source = path.join(process.cwd(), "content", "skills");
const out = path.join(process.cwd(), "public", "skills");

const crcTable = Array.from({ length: 256 }, (_, index) => {
  let value = index;
  for (let bit = 0; bit < 8; bit++) {
    value = value & 1 ? 0xedb88320 ^ (value >>> 1) : value >>> 1;
  }
  return value >>> 0;
});

function crc32(data) {
  let value = 0xffffffff;
  for (const byte of data) value = crcTable[(value ^ byte) & 0xff] ^ (value >>> 8);
  return (value ^ 0xffffffff) >>> 0;
}

function filesIn(directory) {
  return fs.readdirSync(directory, { withFileTypes: true })
    .filter((entry) => entry.name !== ".DS_Store")
    .sort((a, b) => a.name.localeCompare(b.name))
    .flatMap((entry) => {
      const file = path.join(directory, entry.name);
      if (entry.isDirectory()) return filesIn(file);
      if (!entry.isFile()) throw new Error(`Unsupported skill entry: ${file}`);
      return [file];
    });
}

function zipFolder(folder, destination) {
  const localRecords = [];
  const centralRecords = [];
  let offset = 0;

  for (const file of filesIn(folder)) {
    const name = path.relative(source, file).split(path.sep).join("/");
    const filename = Buffer.from(name, "utf8");
    const data = fs.readFileSync(file);
    const compressed = deflateRawSync(data);
    const checksum = crc32(data);
    const modified = fs.statSync(file).mtime;
    const year = Math.max(1980, Math.min(2107, modified.getFullYear()));
    const dosDate = ((year - 1980) << 9) | ((modified.getMonth() + 1) << 5) | modified.getDate();
    const dosTime = (modified.getHours() << 11) | (modified.getMinutes() << 5) | (modified.getSeconds() >> 1);

    const local = Buffer.alloc(30);
    local.writeUInt32LE(0x04034b50, 0);
    local.writeUInt16LE(20, 4);
    local.writeUInt16LE(0x0800, 6); // UTF-8 filenames
    local.writeUInt16LE(8, 8); // DEFLATE
    local.writeUInt16LE(dosTime, 10);
    local.writeUInt16LE(dosDate, 12);
    local.writeUInt32LE(checksum, 14);
    local.writeUInt32LE(compressed.length, 18);
    local.writeUInt32LE(data.length, 22);
    local.writeUInt16LE(filename.length, 26);
    localRecords.push(local, filename, compressed);

    const central = Buffer.alloc(46);
    central.writeUInt32LE(0x02014b50, 0);
    central.writeUInt16LE(20, 4);
    central.writeUInt16LE(20, 6);
    central.writeUInt16LE(0x0800, 8);
    central.writeUInt16LE(8, 10);
    central.writeUInt16LE(dosTime, 12);
    central.writeUInt16LE(dosDate, 14);
    central.writeUInt32LE(checksum, 16);
    central.writeUInt32LE(compressed.length, 20);
    central.writeUInt32LE(data.length, 24);
    central.writeUInt16LE(filename.length, 28);
    central.writeUInt32LE(0, 38);
    central.writeUInt32LE(offset, 42);
    centralRecords.push(central, filename);
    offset += local.length + filename.length + compressed.length;
  }

  if (centralRecords.length / 2 > 0xffff || offset > 0xffffffff) {
    throw new Error(`Skill archive exceeds ZIP format limits: ${folder}`);
  }
  const centralSize = centralRecords.reduce((size, record) => size + record.length, 0);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0);
  end.writeUInt16LE(centralRecords.length / 2, 8);
  end.writeUInt16LE(centralRecords.length / 2, 10);
  end.writeUInt32LE(centralSize, 12);
  end.writeUInt32LE(offset, 16);
  fs.writeFileSync(destination, Buffer.concat([...localRecords, ...centralRecords, end]));
}

fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });

const skills = fs.readdirSync(source, { withFileTypes: true }).filter((entry) => entry.isDirectory());
for (const { name } of skills) {
  zipFolder(path.join(source, name), path.join(out, `${name}.zip`));
}

console.log(`Packed ${skills.length} skill(s) to public/skills/`);
