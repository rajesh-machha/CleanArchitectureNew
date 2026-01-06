import type { NextApiRequest, NextApiResponse } from 'next';
import formidable from 'formidable';
import fs from 'fs';
import path from 'path';

export const config = {
  api: { bodyParser: false }
};

const DATA_PATH = path.join(process.cwd(), 'kyc-data.json');
const UPLOAD_DIR = path.join(process.cwd(), 'public', 'uploads');
if (!fs.existsSync(UPLOAD_DIR)) fs.mkdirSync(UPLOAD_DIR, { recursive: true });

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method !== 'POST') return res.status(405).end();

  const form = new formidable.IncomingForm({ uploadDir: UPLOAD_DIR, keepExtensions: true });
  form.parse(req, (err, fields, files) => {
    if (err) return res.status(500).json({ message: 'Upload error' });
    const name = fields.name as string;
    const file = files.document as formidable.File;
    const id = Date.now().toString();
    const documentUrl = `/uploads/${path.basename(file.filepath)}`;
    let data = [];
    if (fs.existsSync(DATA_PATH)) {
      data = JSON.parse(fs.readFileSync(DATA_PATH, 'utf8'));
    }
    data.push({ id, name, documentUrl, status: 'pending' });
    fs.writeFileSync(DATA_PATH, JSON.stringify(data));
    res.json({ message: 'KYC submitted!' });
  });
}
