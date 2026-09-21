import { useAuth } from "../context/authcontext";

export default function SearchPage() {
  const { user, logout } = useAuth();

  return (
    <div className="search-page">
      <header className="search-header">
        <h1>ResearchLens</h1>
        <div>
          <span>Logged in as {user?.username}</span>
          <button onClick={logout}>Log out</button>
        </div>
      </header>

      <p>Search UI goes here next — this page is just proving auth works end to end.</p>
    </div>
  );
}