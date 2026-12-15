import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  stages: [
    { duration: '1m', target: 50 },   // Naik ke 50 VU
    { duration: '3m', target: 150 },  // Pertahankan beban tinggi 3 menit (picu CPU > 70%)
    { duration: '1m', target: 0 },    // Ramp down
  ],
  thresholds: {
    http_req_failed: ['rate<0.02'],   // Error rate < 2%
  },
};

const BASE_URL = __ENV.ALB_URL || 'http://<ALB-DNS-NAME>';

export default function () {
  const res = http.get(`${BASE_URL}/api/rooms`);
  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  sleep(0.5);
}
