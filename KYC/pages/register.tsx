import { useState } from 'react';

export default function Register() {
  const [name, setName] = useState('');
  const [doc, setDoc] = useState<File | null>(null);
  const [message, setMessage] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!name || !doc) {
      setMessage('Please enter name and upload document.');
      return;
    }
    const formData = new FormData();
    formData.append('name', name);
    formData.append('document', doc);

    const res = await fetch('/api/register', {
      method: 'POST',
      body: formData,
    });
    const data = await res.json();
    setMessage(data.message);
  };

  return (
    <main>
      <h2>KYC Registration</h2>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Full Name"
          value={name}
          onChange={e => setName(e.target.value)}
        /><br />
        <input
          type="file"
          accept="image/*,application/pdf"
          onChange={e => setDoc(e.target.files?.[0] || null)}
        /><br />
        <button type="submit">Submit</button>
      </form>
      <p>{message}</p>
    </main>
  );
}
