import {formatReport, isViewer} from './report.js';
import {rememberIssue,restoreIssue,forgetIssue} from './issue-draft.js';
import {viewerProbe} from './probe.js';
import {captureViewer, screenshotName} from './capture.js';
import {releaseLinks, STATUS_MESSAGE} from './release-check.js';

const start = document.querySelector('#start');
const capture = document.querySelector('#capture');
const captureStatus = document.querySelector('#capture-status');
const submit = document.querySelector('#submit');
const status = document.querySelector('#status');
const result = document.querySelector('#result');
const submitPanel = document.querySelector('#submit-panel');
const issueStatus = document.querySelector('#issue-status');
const activity = document.querySelector('#activity');
const draft = document.querySelector('#draft-panel');
let metrics;
const storage = {
  getItem: key => localStorage.getItem(key),
  setItem: (key,value) => localStorage.setItem(key,value),
  removeItem: key => localStorage.removeItem(key)
};

function showDraft() { draft.hidden = !restoreIssue(storage); }
async function openGitHub(url) {
  try {
    await chrome.tabs.create({url,active:true});
  } catch {
    issueStatus.textContent = 'GitHub 탭을 열지 못했습니다. 제보 양식 다시 열기를 눌러 주세요.';
  }
}
showDraft();
let tabId;
let windowId;
let poll;

async function apply(action) {
  clearTimeout(poll);
  start.disabled = true;
  submitPanel.hidden = result.hidden = true;
  metrics = undefined;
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
      metrics = state.metrics;
      submitPanel.hidden = result.hidden = false;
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
submit.addEventListener('click', () => {
  if (!metrics) return;
  const url = rememberIssue(storage,metrics,activity.value);
  showDraft();
  void openGitHub(url);
});
document.querySelector('#resume').addEventListener('click', () => {
  const url = restoreIssue(storage);
  if (url) void openGitHub(url);
  else {
    showDraft();
    issueStatus.textContent = '보관 시간이 지났습니다. 다시 측정해 주세요.';
  }
});
document.querySelector('#forget').addEventListener('click', () => {
  forgetIssue(storage);
  showDraft();
  issueStatus.textContent = '이 브라우저의 제보 기록을 지웠습니다.';
});
capture.addEventListener('click', async () => {
  capture.disabled = true;
  try {
    const png = await captureViewer(chrome.tabs,windowId,tabId);
    const link = document.createElement('a');
    link.href = png;
    link.download = screenshotName();
    link.click();
    captureStatus.textContent = 'PNG 저장을 요청했습니다. 공개 이슈에 첨부하기 전에 화면을 확인하세요.';
  } catch {
    captureStatus.textContent = '캡처하지 못했습니다. 경주 트윈 탭을 앞에 둔 채 다시 시도하세요.';
  } finally {
    capture.disabled = false;
  }
});
const [tab] = await chrome.tabs.query({active:true, currentWindow:true});
if (tab?.id !== undefined && tab.windowId !== undefined && isViewer(tab.url)) {
  tabId = tab.id;
  windowId = tab.windowId;
  capture.disabled = false;
  await apply('read');
} else {
  status.textContent = '경주 트윈(twin.gyeongju.rhee.life) 탭에서만 동작합니다.';
}

async function showReleaseNotice() {
  try {
    const status = await chrome.runtime.sendMessage({type: STATUS_MESSAGE});
    const links = releaseLinks(status?.version, chrome.runtime.getManifest().version);
    if (!links) return;
    document.querySelector('#release-version').textContent = '새 버전 ' + links.version + '을 설치할 수 있습니다.';
    document.querySelector('#release-zip').href = links.zip;
    document.querySelector('#release-sha').href = links.sha256;
    document.querySelector('#release-notice').hidden = false;
  } catch { /* release discovery never affects measuring or capturing */ }
}
void showReleaseNotice();
