import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  vus: 10,
  iterations: 50,
};

export default function () {
  let res1 = http.post('http://localhost:8001/send/file_transfer/medium');
  check(res1, {
    'status is 200': (r) => r.status === 200,
  });

  let res2 = http.post('http://localhost:8002/receive/file_transfer/medium');
  check(res2, {
    'status is 200': (r) => r.status === 200,
  });

  sleep(1);
}
