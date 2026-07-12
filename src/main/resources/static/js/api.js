/*
 * api.js - one small shared helper used by every page.
 *
 * LOGIC (simple to follow):
 * - After login/register, we save the JWT token in the browser's
 *   localStorage under the key "smartnivesh_token".
 * - Every future API call reads that token and attaches it as
 *   "Authorization: Bearer <token>" - this is exactly what JwtAuthFilter
 *   on the backend expects.
 * - If a page needs the user to be logged in and no token exists,
 *   we redirect back to the login page.
 */

const API_BASE = ""; // same origin, since frontend is served by the same Spring Boot app

function saveToken(token) {
  localStorage.setItem("smartnivesh_token", token);
}

function getToken() {
  return localStorage.getItem("smartnivesh_token");
}

function logout() {
  localStorage.removeItem("smartnivesh_token");
  window.location.href = "/index.html";
}

function requireLogin() {
  if (!getToken()) {
    window.location.href = "/index.html";
  }
}

/** Wrapper around fetch() that automatically attaches the JWT token. */
async function apiFetch(path, options = {}) {
  const headers = options.headers || {};
  headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers["Authorization"] = "Bearer " + token;

  const response = await fetch(API_BASE + path, { ...options, headers });

  if (response.status === 401) {
    logout();
    return null;
  }
  return response;
}
