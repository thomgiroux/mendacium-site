import test from 'node:test';
import assert from 'node:assert/strict';
import { momentum, track, poseAt } from '../scripts/spin.mjs';

function flick(dx, dy, hold = 0) {
  const pointer = { scale: .01, samples: [] };
  const sample = (clientX, clientY, timeStamp) => track(pointer, { clientX, clientY, timeStamp });
  sample(0, 0, 0);
  sample(dx, dy, 50);
  sample(dx, dy, 50 + hold);
  return momentum(pointer);
}

test('inertia follows the last drag on either axis and diagonal', () => {
  for (const [dx, dy] of [[60,0],[-60,0],[0,60],[0,-60],[30,-40],[-30,40]]) {
    const f = flick(dx, dy);
    assert.equal(f.x, dy / Math.hypot(dx, dy));
    assert.equal(f.y, dx / Math.hypot(dx, dy));
  }
  const pointer = { samples: [], scale: .01 };
  for (const [clientX,timeStamp] of [[0,0],[250,110],[160,210],[160,220]]) {
    track(pointer,{clientX,clientY:10,timeStamp});
  }
  assert.equal(momentum(pointer).y,-1);
});

test('a click or a stationary hold cannot launch a spin', () => {
  assert.equal(flick(0,0),null);
  assert.equal(flick(120,55,180),null);
  assert.equal(poseAt(null,0).angle,0);
  assert.equal(poseAt(null,1.1).done,true);
});

test('release speed controls spin with bounded speed and continuous deceleration', () => {
  const slow = flick(10,0), fast = flick(1000,0);
  assert.ok(slow.speed < fast.speed && slow.duration < fast.duration);
  assert.equal(fast.speed,20);
  let lastAngle = 0, previousStep = Infinity;
  for (let i=1; i<=250; i++) {
    const pose = poseAt(fast,i/100);
    const step = pose.angle - lastAngle;
    assert.ok(step>=0 && step<previousStep);
    assert.equal(pose.blend,0);
    lastAngle = pose.angle;
    previousStep = step;
  }
  assert.ok(lastAngle > Math.PI * 2);
  assert.ok(previousStep < 1e-6);
});

test('return is smooth and rejoins idle rotation at the normal angular speed', () => {
  const f = flick(-150,20);
  const middle = poseAt(f,f.duration + .525);
  assert.ok(Math.abs(middle.blend - .5) < 1e-8);
  const end = poseAt(f,3.6);
  assert.equal(end.done,true);
  assert.equal(end.blend,1);
  assert.ok(Math.abs(poseAt(f,3.7).idleSeconds - end.idleSeconds - .1)<1e-9);
});

test('a long press followed by a quick flick uses only the recent movement', () => {
  const pointer = { samples: [], scale: .01 };
  for (const [clientX,timeStamp] of [[0,0],[0,1000],[90,1070],[90,1075]]) {
    track(pointer,{clientX,clientY:10,timeStamp});
  }
  const f = momentum(pointer);
  assert.equal(f.y,1);
  assert.equal(f.speed,12);
});
