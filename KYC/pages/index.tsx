import Link from 'next/link';

export default function Home() {
  return (
    <main>
      <h1>KYC App</h1>
      <ul>
        <li><Link href="/register">Register</Link></li>
        <li><Link href="/admin">Admin Panel</Link></li>
      </ul>
    </main>
  );
}
