import type { NextApiRequest, NextApiResponse } from 'next';
import fs from 'fs';
import path from 'path';

const DATA_PATH = path.join(process.cwd(), 'kyc-data.json');

export default function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method === 'GET') {
    let data = [];
    if (fs.existsSync(DATA_PATH)) {
      data = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8'));
    }
    res.json(data);
  } else if (req.method === 'POST') {
    const { id, status } = req.body;
    let data = [];
    if (fs.existsSync(DATA_PATH)) {
      data = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8'));
    }
    data = data.map((r: any) => r.id === id ? { ...r, status } : r);
    fs.writeFileSync(DATA_PATH, JSON.stringify(data));
    res.json({ message: 'Status updated' });
  } else {
    res.status(405).end();
  }
}
