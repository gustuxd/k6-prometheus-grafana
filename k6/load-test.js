import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE_URL = __ENV.API_BASE_URL || 'http://api:8000';

export const options = {
  stages: [
    { duration: '30s', target: 20 },   // Ramp up to 20 VUs
    { duration: '1m', target: 50 },    // Stay at 50 VUs
    { duration: '30s', target: 100 },  // Ramp up to 100 VUs
    { duration: '2m', target: 100 },   // Stay at 100 VUs
    { duration: '30s', target: 0 },    // Ramp down
  ],
  thresholds: {
    http_req_duration: ['p(95)<2000'],
    http_req_failed: ['rate<0.05'],
  },
};

const createdIds = [];

export function setup() {
  // pre-create an user so GET has something to fetch during ramp-up
  // this is not strictly necessary, but it can make the test more realistic
  const res = http.post(`${BASE_URL}/users`, JSON.stringify({
    name: 'Bootstrap User',
    email: 'bootstrap@example.com',
  }), { headers: { 'Content-Type': 'application/json' } });
  if (res.status === 200) {
    const body = JSON.parse(res.body);
    createdIds.push(body.id);
  }
  return { createdIds };
}

export default function (data) {
  const vu = __VU;
  const iter = __ITER;
  const email = `user-vu${vu}-iter${iter}-${Date.now()}@example.com`;
  const name = `User ${vu}-${iter}`;

  // create user
  const createRes = http.post(`${BASE_URL}/users`, JSON.stringify({
    name,
    email,
  }), { headers: { 'Content-Type': 'application/json' } });

  const createOk = check(createRes, {
    'create status 200': (r) => r.status === 200,
  });
  if (!createOk) {
    console.warn(`Create failed: ${createRes.status} ${createRes.body}`);
  }

  let id = null;
  if (createRes.status === 200) {
    const body = JSON.parse(createRes.body);
    id = body.id;
  }

  sleep(0.1);

  // fetch user
  const fetchId = id !== null ? id : (data.createdIds.length > 0 ? data.createdIds[Math.floor(Math.random() * data.createdIds.length)] : 1);
  const getRes = http.get(`${BASE_URL}/users/${fetchId}`);

  check(getRes, {
    'get status 200': (r) => r.status === 200,
  });

  sleep(0.2);
}
