import { useEffect, useState } from 'react';

type KYCRequest = {
  id: string;
  name: string;
  documentUrl: string;
  status: string;
};

export default function Admin() {
  const [requests, setRequests] = useState<KYCRequest[]>([]);

  useEffect(() => {
    fetch('/api/kyc')
      .then(res => res.json())
      .then(data => setRequests(data));
  }, []);

  const handleAction = async (id: string, status: string) => {
    await fetch('/api/kyc', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id, status }),
    });
    setRequests(reqs => reqs.map(r => r.id === id ? { ...r, status } : r));
  };

  return (
    <main>
      <h2>Admin Panel</h2>
      <ul>
        {requests.map(r => (
          <li key={r.id}>
            <b>{r.name}</b> - Status: {r.status}
            <br />
            <a href={r.documentUrl} target="_blank" rel="noopener noreferrer">View Document</a>
            <br />
            {r.status === 'pending' && (
              <>
                <button onClick={() => handleAction(r.id, 'approved')}>Approve</button>
                <button onClick={() => handleAction(r.id, 'rejected')}>Reject</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </main>
  );
}
