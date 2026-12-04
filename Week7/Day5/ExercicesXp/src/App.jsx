import { BrowserRouter, Routes, Route, NavLink } from 'react-router-dom';
import 'bootstrap/dist/css/bootstrap.min.css';
import ErrorBoundary from './ErrorBoundary.jsx';
import PostList from './PostList.jsx';
import Example1 from './Example1.jsx';
import Example2 from './Example2.jsx';
import Example3 from './Example3.jsx';

function HomeScreen() {
  return <h1>Home</h1>;
}

function ProfileScreen() {
  return <h1>Profile Screen</h1>;
}

function ShopScreen() {
  throw new Error('Shop crashed');
}

const WEBHOOK_URL = 'https://webhook.site/00000000-0000-0000-0000-000000000000';

export default function App() {
  const sendPostData = async () => {
    try {
      const response = await fetch(WEBHOOK_URL, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          key1: 'myusername',
          email: 'mymail@gmail.com',
          name: 'Isaac',
          lastname: 'Doe',
          age: 27
        })
      });
      const text = await response.text();
      console.log(response.status, text);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <BrowserRouter>
      <div className="container py-3">
        <nav className="nav nav-pills mb-4">
          <NavLink className="nav-link" to="/">
            Home
          </NavLink>
          <NavLink className="nav-link" to="/profile">
            Profile
          </NavLink>
          <NavLink className="nav-link" to="/shop">
            Shop
          </NavLink>
        </nav>

        <Routes>
          <Route
            path="/"
            element={
              <ErrorBoundary>
                <HomeScreen />
              </ErrorBoundary>
            }
          />
          <Route
            path="/profile"
            element={
              <ErrorBoundary>
                <ProfileScreen />
              </ErrorBoundary>
            }
          />
          <Route
            path="/shop"
            element={
              <ErrorBoundary>
                <ShopScreen />
              </ErrorBoundary>
            }
          />
        </Routes>

        <hr />
        <PostList />
        <hr />
        <Example1 />
        <Example2 />
        <Example3 />
        <hr />
        <button type="button" className="btn btn-primary" onClick={sendPostData}>
          Press me to post some data
        </button>
      </div>
    </BrowserRouter>
  );
}
