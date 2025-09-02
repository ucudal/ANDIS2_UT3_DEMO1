import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  vus: 10,
  iterations: 100,
};

export default function () {
  let res = http.post('http://localhost:8001/send/rpc/small');
  check(res, {
    'status is 200': (r) => r.status === 200,
  });

  sleep(1);
}
