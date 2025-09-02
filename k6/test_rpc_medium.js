import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  vus: 1,
  iterations: 1,
};

export default function () {
  let res = http.post('http://localhost:8001/send/rpc/medium');
  check(res, {
    'status is 200': (r) => r.status === 200,
  });

  sleep(1);
}
