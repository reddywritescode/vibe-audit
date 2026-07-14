import fs from "node:fs";
import path from "node:path";
import zlib from "node:zlib";

const OUT = path.dirname(new URL(import.meta.url).pathname);

function crc32(buf) {
  let c = ~0;
  for (const byte of buf) {
    c ^= byte;
    for (let k = 0; k < 8; k += 1) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  }
  return ~c >>> 0;
}

function chunk(type, data) {
  const head = Buffer.from(type);
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length);
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([head, data])));
  return Buffer.concat([len, head, data, crc]);
}

function png(width, height, rgb) {
  const rows = [];
  for (let y = 0; y < height; y += 1) {
    const row = Buffer.alloc(1 + width * 3);
    row[0] = 0;
    for (let x = 0; x < width; x += 1) {
      const offset = 1 + x * 3;
      row[offset] = rgb[0];
      row[offset + 1] = rgb[1];
      row[offset + 2] = rgb[2];
    }
    rows.push(row);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = 2;
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk("IHDR", ihdr),
    chunk("IDAT", zlib.deflateSync(Buffer.concat(rows))),
    chunk("IEND", Buffer.alloc(0)),
  ]);
}

const frames = [
  ["gallery-01.png", [185, 28, 28]],
  ["gallery-02.png", [23, 32, 51]],
  ["gallery-03.png", [21, 128, 61]],
  ["gallery-04.png", [180, 83, 9]],
  ["gallery-05.png", [37, 99, 235]],
  ["thumbnail.png", [15, 23, 42]],
];

for (const [name, color] of frames) {
  fs.writeFileSync(path.join(OUT, name), png(1200, 675, color));
}

console.log("generated Product Hunt gallery PNGs");
