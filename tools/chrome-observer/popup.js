import {formatReport, issueURL, isViewer} from './report.js';
import {viewerProbe} from './probe.js';

const start = document.querySelector('#start');
const submit = document.querySelector('#submit');
const status = document.querySelector('#status');
const result = document.querySelector('#result');
const notice = document.querySelector('#notice');
let url;
let tabId;
let poll;

async function apply(action) {
  clearTimeout(poll);
  start.disabled = true;
  submit.hidden = notice.hidden = result.hidden = true;
  url = undefined;
  try {
    const [{result: state}] = await chrome.scripting.executeScript({
      target:{tabId}, func:viewerProbe, args:[action]
    });
    if (state?.status === 'running') {
      status.textContent = '측정 중. 이 탭을 앞에 둔 채 카메라를 움직여 보세요.';
      poll = setTimeout(() => void apply('read'), 400);
      return;
    }
    if (state?.status === 'done' && state.metrics) {
      status.textContent = state.metrics.scene ? '측정 완료' : '측정 완료. 현재 배포에서는 3D 프레임을 제공하지 않았습니다.';
      result.textContent = formatReport(state.metrics);
      url = issueURL(state.metrics);
      submit.hidden = notice.hidden = result.hidden = false;
    } else if (state?.status === 'interrupted') {
      status.textContent = '측정을 완료하지 못했습니다. 뷰어가 로드됐고 탭이 활성 상태인지 확인하세요.';
    } else {
      status.textContent = '측정 준비 완료';
    }
  } catch {
    status.textContent = '뷰어 탭을 열고 확장 아이콘을 다시 눌러 주세요.';
  }
  start.disabled = false;
}
start.addEventListener('click', () => void apply('start'));
submit.addEventListener('click', () => { if (url) void chrome.tabs.create({url}); });
const [tab] = await chrome.tabs.query({active:true, currentWindow:true});
if (tab?.id !== undefined && isViewer(tab.url)) {
  tabId = tab.id;
  await apply('read');
} else {
  status.textContent = '경주 트윈(twin.gyeongju.rhee.life) 탭에서만 동작합니다.';
}
