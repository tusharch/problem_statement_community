import { Routes, Route, Navigate } from "react-router-dom";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import Home from "./pages/Home";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Search from "./pages/Search";
import PeopleSearch from "./pages/PeopleSearch";
import ProblemDetail from "./pages/ProblemDetail";
import NewProblem from "./pages/NewProblem";
import Profile from "./pages/Profile";
import UserProfile from "./pages/UserProfile";
import Inbox from "./pages/Inbox";
import InboxThread from "./pages/InboxThread";
import About from "./pages/About";
import Landing from "./pages/Landing";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/about" element={<About />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route
          path="/search"
          element={
            <ProtectedRoute>
              <Search />
            </ProtectedRoute>
          }
        />
        <Route
          path="/search/people"
          element={
            <ProtectedRoute>
              <PeopleSearch />
            </ProtectedRoute>
          }
        />
        <Route
          path="/problems/new"
          element={
            <ProtectedRoute>
              <NewProblem />
            </ProtectedRoute>
          }
        />
        <Route
          path="/problems/:id"
          element={
            <ProtectedRoute>
              <ProblemDetail />
            </ProtectedRoute>
          }
        />
        <Route
          path="/profile"
          element={
            <ProtectedRoute>
              <Profile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/users/:username"
          element={
            <ProtectedRoute>
              <UserProfile />
            </ProtectedRoute>
          }
        />
        <Route
          path="/inbox"
          element={
            <ProtectedRoute>
              <Inbox />
            </ProtectedRoute>
          }
        />
        <Route
          path="/inbox/:username"
          element={
            <ProtectedRoute>
              <InboxThread />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
