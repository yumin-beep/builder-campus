import * as THREE from 'three';
import { probeIrr } from './world.js';
import { url } from './base.js';

const BH = '"Black Han Sans"', DH = '"Do Hyeon"', JU = '"Jua"', GU = '"Gugi"', PR = 'Pretendard, "Apple SD Gothic Neo", sans-serif';
export const FONT_TEXT = [[BH, '유민오락실귀사정화의밤요리왕천재럭키더비신입공채면접장붕어빵만화방만'], [DH, '작업실빨래방포차분식따뜻한음료차가운면접대기석신속배달의류수거함데스크바스온글밥상머리게시판'], [JU, '붕어빵개원여기에쓰레기버리지마시오밤새지켜봄'], [GU, 'LEVEL0게임개발연구동아리PC방']];
export const loadFonts = () => Promise.race([Promise.all(FONT_TEXT.map(([f, t]) => document.fonts.load(`40px ${f}`, t).catch(() => 0))), new Promise(r => setTimeout(r, 3500))]);

const IMG = {}; const img = n => IMG[n] ||= new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = url(`m/${n}.webp`); });
const cover = (g, i, x, y, w, h) => { if (!i) return; const s = Math.max(w / i.width, h / i.height), a = w / s, b = h / s; g.drawImage(i, (i.width - a) / 2, (i.height - b) / 2, a, b, x, y, w, h); };
// 칸에 맞는 크기로 한 줄 쓰기
function line(g, t, x, y, w, h, font, { align = 'center', weight = '', track = 0 } = {}) {
  g.textBaseline = 'middle'; g.textAlign = align; g.letterSpacing = '0px'; let s = h; g.font = `${weight} ${s}px ${font}`; g.letterSpacing = track * s + 'px';
  const m = g.measureText(t).width; if (m > w) { s *= w / m; g.font = `${weight} ${s}px ${font}`; g.letterSpacing = track * s + 'px'; } g.fillText(t, x, y + s * .04); return s;
}
const bg = (g, w, h, c) => { g.fillStyle = c; g.fillRect(0, 0, w, h); };
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
const neon = (g, t, x, y, w, h, font, col) => { g.save(); g.fillStyle = col; g.shadowColor = col; g.shadowBlur = h * .22; line(g, t, x, y, w, h, font); g.shadowBlur = 0; g.fillStyle = col; line(g, t, x, y, w, h, font); g.restore(); };
const vert = (g, t, w, h, font, col, pad = .06) => { const n = t.length, c = h * (1 - pad * 2) / n, s = Math.min(w * .82, c * .98); g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '0px'; g.font = `${s}px ${font}`; [...t].forEach((k, i) => g.fillText(k, w / 2, h * pad + c * (i + .53))); };
const lamps = (g, w, h, n, col) => { for (let i = 0; i < n; i++) for (const y of [h * .07, h * .93]) { g.fillStyle = i % 2 ? col : '#fff6d8'; g.beginPath(); g.arc(w * (i + .5) / n, y, h * .032, 0, 7); g.fill(); } };

const T = (ko, en) => l => l ? en : ko;
const CAB = {
  cut: ['CUT THE WONDERLAND', '#c9c7c0', '#111', BH], survive: ['SURVIVE: CAT JOB', '#ffcf2e', '#15161c', BH], orc: [T('오크가 농사를?', 'ORC FARM'), '#4a2f18', '#ffe08a', BH], standoff: ['STANDOFF', '#0b2b30', '#5ff2e2', GU], purify: [T('정화의 밤', 'PURIFICATION'), '#1a0d26', '#c69bff', BH], cook: [T('요리왕천재', 'COOKING KING'), '#f2602a', '#fff3cf', BH], fate: ['FATE SHEARS', '#2a0509', '#ff5e4a', BH], derby: [T('럭키 더비', 'LUCKY DERBY'), '#0f6b3c', '#fff6b0', BH], '3c': ['3COUNTRY 2017', '#5b2f14', '#ffd98a', BH],
};
const code = (g, w, h, seed = 1, c = '#0f1420') => { bg(g, w, h, c); g.fillStyle = '#1b2333'; g.fillRect(0, 0, w * .16, h); g.fillRect(0, 0, w, h * .07); const P = ['#7aa2ff', '#c3e88d', '#ffcb6b', '#89ddff', '#f78c6c', '#8a94ad']; let r = seed * 97; const R = () => (r = (r * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 18; i++) { let x = w * (.19 + .035 * Math.floor(R() * 4)); const y = h * (.12 + i * .048); if (R() < .12) continue; for (let k = 0; k < 2 + R() * 4; k++) { const q = w * (.03 + R() * .13); g.fillStyle = P[Math.floor(R() * 6)]; g.fillRect(x, y, q, h * .02); x += q + w * .012; if (x > w * .9) break; } } for (let i = 0; i < 9; i++) { g.fillStyle = '#4c5877'; g.fillRect(w * .02, h * (.12 + i * .06), w * (.05 + R() * .07), h * .018); } };

// 이름 → 그리기
const D = {
  arcade: (g, w, h, l) => {
    bg(g, w, h, '#0c0a1c'); g.strokeStyle = '#36d6ff'; g.lineWidth = h * .025; rr(g, h * .13, h * .15, w - h * .26, h * .7, h * .14); g.stroke(); lamps(g, w, h, 46, '#ff6fb5');
    const t = l ? 'YUMIN ARCADE' : '유민오락실', C = ['#ff5f9e', '#ffd23f', '#4fe3c1', '#ff8a3c', '#7fb2ff']; g.font = `${h * .7}px ${BH}`; g.textBaseline = 'middle'; g.textAlign = 'center'; const st = l ? h * .56 : h * .98, x0 = w / 2 - (t.length - 1) * st / 2;
    [...t].forEach((k, i) => { g.fillStyle = C[i % 5]; g.shadowColor = C[i % 5]; g.shadowBlur = h * .18; g.fillText(k, x0 + i * st, h * .53); g.shadowBlur = 0; });
    const sx = t.length * st / 2 + h * .2; g.fillStyle = '#fff3c9'; line(g, l ? '9 GAMES' : '게임 9대', w / 2 - sx - (w / 2 - sx) * .46, h * .53, (w / 2 - sx) * .62, h * .36, BH); line(g, l ? 'NO COINS' : '동전 필요 없음', w / 2 + sx + (w / 2 - sx) * .46, h * .53, (w / 2 - sx) * .66, h * .36, BH);
  },
  club: (g, w, h, l) => { bg(g, w, h, '#f7f3e8'); g.fillStyle = '#d8322a'; g.fillRect(0, 0, w * .335, h); g.fillStyle = '#fff'; line(g, 'LEVEL0', w * .168, h * .52, w * .28, h * .56, GU); g.fillStyle = '#1b2230'; line(g, l ? 'GAME DEV CLUB' : '게임개발연구동아리', w * .667, h * .52, w * .61, h * .5, BH); },
  level0: (g, w, h) => { bg(g, w, h, '#1b1118'); neon(g, 'LEVEL0', w / 2, h * .52, w * .88, h * .66, GU, '#ff8a4a'); },
  work: (g, w, h, l) => { bg(g, w, h, '#f6e6c4'); g.fillStyle = '#3a2417'; line(g, l ? 'YUMIN STUDIO' : '유민 작업실', w * .5, h * .52, w * .5, h * .7, DH); g.font = `${h * .26}px ${DH}`; g.fillStyle = '#a4502c'; line(g, l ? 'Web' : '웹 · 앱', w * .12, h * .52, w * .16, h * .32, DH); line(g, l ? 'Server' : '서버 · AI', w * .88, h * .52, w * .18, h * .32, DH); },
  office: (g, w, h, l) => { bg(g, w, h, '#e9f0ff'); g.fillStyle = '#16233f'; g.fillRect(0, h * .9, w, h * .1); line(g, l ? 'YOUR COMPANY  Interview room' : '귀사 신입 공채 면접장', w / 2, h * .47, w * .84, h * .56, BH); },
  tower: (g, w, h, l) => { bg(g, w, h, '#142244'); neon(g, l ? 'YOUR COMPANY' : '귀 사', w / 2, h * .52, w * .84, h * .74, BH, '#dbe8ff'); },
  wall: (g, w, h, l) => { bg(g, w, h, '#1b2a4a'); g.fillStyle = '#f2f6ff'; line(g, l ? 'New Graduate Interviews' : '신입 공개채용 면접', w / 2, h * .52, w * .86, h * .52, BH); },
  part: (g, w, h, l) => { bg(g, w, h, '#1b2a4a'); g.fillStyle = 'rgba(230,238,255,.92)'; for (let y = 0; y < 3; y++) for (let x = 0; x < 5; x++) { line(g, (x + y) % 2 ? (l ? 'Your Company' : '귀사') : (l ? '귀사' : 'YOUR COMPANY'), w * (x + .5) / 5, h * (y + .5) / 3, w * .15, h * .13, BH); } },
  wait: (g, w, h, l) => { bg(g, w, h, '#f4f7ff'); g.fillStyle = '#16233f'; line(g, l ? 'Waiting' : '면접 대기석', w / 2, h * .52, w * .8, h * .56, DH); },
  notice: (g, w, h, l) => {
    bg(g, w, h, '#fbfcfd'); g.fillStyle = '#16233f'; g.fillRect(0, 0, w, h * .16); g.fillStyle = '#fff'; line(g, l ? 'NOTICE' : '면접 안내', w / 2, h * .085, w * .7, h * .09, BH); g.fillStyle = '#1c2434';
    const t = l ? ['1. You are the interviewer.', '2. Pick any question you like.', '3. The applicant is a cat.', '4. Please do not pet the', '    applicant before the result.'] : ['1. 면접관은 방문하신 분임', '2. 질문은 마음대로 골라도 됨', '3. 지원자는 고양이임', '4. 결과 발표 전에 지원자를', '    쓰다듬지 말 것']; t.forEach((k, i) => line(g, k, w * .09, h * (.27 + i * .11), w * .84, h * .062, PR, { align: 'left', weight: 600 }));
    g.strokeStyle = '#d8322a'; g.fillStyle = '#d8322a'; g.lineWidth = w * .012; g.beginPath(); g.arc(w * .79, h * .88, w * .1, 0, 7); g.stroke(); line(g, l ? 'HR' : '인사', w * .79, h * .885, w * .14, h * .06, BH);
  },
  banner: (g, w, h, l) => { bg(g, w, h, '#e6eeff'); g.fillStyle = '#1b2a4a'; g.fillRect(0, h * .72, w, h * .28); vert(g, l ? 'INTERVIEW' : '면접장', w, h * .7, BH, '#1b2a4a', .07); g.fillStyle = '#fff'; line(g, l ? 'this way' : '이쪽임', w / 2, h * .8, w * .7, h * .07, DH); line(g, '←', w / 2, h * .9, w * .7, h * .12, PR, { weight: 800 }); },
  vert: (g, w, h) => { bg(g, w, h, '#1a1530'); vert(g, '오락실', w, h, BH, '#5fe2ff', .05); },
  vertR: (g, w, h, l) => { bg(g, w, h, '#ff4f94'); g.strokeStyle = '#ffe27a'; g.lineWidth = w * .05; rr(g, w * .06, w * .06, w * .88, h - w * .12, w * .12); g.stroke(); vert(g, l ? 'GAMES' : '오락실', w, h, BH, '#fff', .06); },
  comic: (g, w, h, l) => { bg(g, w, h, '#d92f2f'); g.fillStyle = '#fff'; line(g, l ? 'COMICS 3F' : '만화방 3F', w / 2, h * .52, w * .84, h * .7, BH); }, pc: (g, w, h) => { bg(g, w, h, '#2b57d9'); g.fillStyle = '#fff'; line(g, 'PC방 3F', w / 2, h * .52, w * .84, h * .7, BH); },
  insert: (g, w, h, l) => { g.clearRect(0, 0, w, h); neon(g, l ? 'NO COINS NEEDED' : '전부 공짜임', w / 2, h * .52, w * .9, h * .74, BH, '#ffd23f'); }, claw: (g, w, h, l) => { bg(g, w, h, '#ff9ec7'); g.fillStyle = '#5b1739'; line(g, l ? 'CLAW' : '인형 뽑기', w / 2, h * .53, w * .8, h * .72, BH); },
  coin: (g, w, h, l) => { bg(g, w, h, '#fff1b8'); g.fillStyle = '#6a4300'; line(g, l ? 'CHANGE' : '동전 교환', w / 2, h * .36, w * .84, h * .36, BH); g.fillStyle = '#b3261e'; line(g, l ? 'out of order' : '고장남', w / 2, h * .74, w * .7, h * .24, JU); },
  board: (g, w, h, l) => { bg(g, w, h, '#efe6cf'); g.fillStyle = '#2f2a20'; line(g, l ? 'NOTICE BOARD' : '골목 게시판', w / 2, h * .52, w * .8, h * .74, BH); },
  memo1: (g, w, h, l) => { bg(g, w, h, '#fff3c4'); g.fillStyle = '#2c2a24'; line(g, l ? 'JOB WANTED' : '일자리 구함', w / 2, h * .18, w * .8, h * .2, BH); IMG['face-forced_smile']?.then(i => i && cover(g, i, w * .3, h * .3, w * .4, w * .4)); line(g, l ? 'cat / Unity, Unreal' : '고양이 / 유니티 · 언리얼', w / 2, h * .9, w * .86, h * .1, PR, { weight: 700 }); },
  memo2: (g, w, h, l) => { bg(g, w, h, '#ffdcd6'); g.fillStyle = '#8f2b20'; (l ? ['Red', 'bean', 'or', 'custard?'] : ['팥', '아니면', '슈크림', '?']).forEach((k, i) => line(g, k, w / 2, h * (.17 + i * .22), w * .8, h * .19, JU)); },
  memo3: (g, w, h, l) => { bg(g, w, h, '#dfeaff'); g.fillStyle = '#1b2a4a'; line(g, l ? 'Alley meeting' : '반상회', w / 2, h * .16, w * .8, h * .17, BH); (l ? ['Thu 7pm', 'Topic:', 'bungeoppang', 'prices'] : ['목요일 저녁 7시', '안건', '붕어빵 가격', '인상 반대']).forEach((k, i) => line(g, k, w / 2, h * (.36 + i * .15), w * .84, h * .1, JU)); },
  post: (g, w, h, l) => { bg(g, w, h, '#fff'); g.fillStyle = '#c8322b'; line(g, l ? 'POST' : '우편', w / 2, h * .52, w * .8, h * .6, BH); }, bung: (g, w, h, l) => { bg(g, w, h, '#fff0c4'); g.fillStyle = '#c23a16'; line(g, l ? 'BUNGEOPPANG' : '붕 어 빵', w / 2, h * .36, w * .8, h * .5, BH); g.fillStyle = '#3a2417'; line(g, l ? '3 for 2,000 won' : '3개 2,000원', w / 2, h * .79, w * .7, h * .22, JU); },
  trash: (g, w, h, l) => { bg(g, w, h, '#f5e25e'); g.fillStyle = '#111'; line(g, l ? 'NO DUMPING' : '쓰레기', w / 2, h * .27, w * .86, h * .3, JU); line(g, l ? "I'm watching" : '버리지 마시오', w / 2, h * .57, w * .86, h * .22, JU); g.fillStyle = '#c22'; line(g, l ? '(all night)' : '(밤새 지켜봄)', w / 2, h * .83, w * .7, h * .15, JU); },
  vend: (g, w, h, l) => { bg(g, w, h, '#fff'); g.fillStyle = '#2b57d9'; g.fillRect(0, 0, w / 2, h); g.fillStyle = '#d8322a'; g.fillRect(w / 2, 0, w / 2, h); g.fillStyle = '#fff'; line(g, l ? 'COLD' : '차가운 음료', w * .25, h * .54, w * .4, h * .62, DH); line(g, l ? 'HOT' : '따뜻한 음료', w * .75, h * .54, w * .4, h * .62, DH); },
  deliv: (g, w, h, l) => { bg(g, w, h, '#fff'); g.fillStyle = '#d8322a'; line(g, l ? 'FAST' : '신속', w / 2, h * .33, w * .8, h * .4, BH); line(g, l ? 'DELIVERY' : '배달', w / 2, h * .72, w * .8, h * .4, BH); }, cloth: (g, w, h, l) => { bg(g, w, h, '#e8f2ea'); g.fillStyle = '#2a5c43'; line(g, l ? 'CLOTHES' : '의류', w / 2, h * .33, w * .8, h * .36, BH); line(g, l ? 'recycling' : '수거함', w / 2, h * .7, w * .8, h * .36, BH); },
  v1: (g, w, h, l) => { bg(g, w, h, '#fff4dc'); g.fillStyle = '#3a2417'; line(g, l ? 'STUDIO' : '작업실', w / 2, h * .42, w * .86, h * .36, DH); g.fillStyle = '#a4502c'; line(g, '1F', w / 2, h * .76, w * .4, h * .22, BH); }, v2: (g, w, h, l) => { bg(g, w, h, '#1f6fd6'); g.fillStyle = '#fff'; line(g, '24', w / 2, h * .36, w * .7, h * .46, BH); line(g, l ? 'LAUNDRY' : '빨래방', w / 2, h * .76, w * .84, h * .26, DH); }, v3: (g, w, h, l) => { bg(g, w, h, '#d8322a'); g.fillStyle = '#ffe9a8'; line(g, l ? 'NOODLES' : '분식', w / 2, h * .52, w * .84, h * .5, BH); },
};
D.vertL = D.vertR; for (const k of ['v1', 'v2', 'v3']) D[k + 'L'] = D[k];
[0, 1, 2].forEach(i => { D['np' + i] = (g, w, h, l) => { bg(g, w, h, '#fff'); g.fillStyle = '#16233f'; line(g, l ? 'Interviewer ' + (i + 1) : '면접관 ' + (i + 1), w / 2, h * .54, w * .8, h * .62, PR, { weight: 800 }); }; });
Object.entries({ widget: ['데스크바스', 'DESKBAS'], ongeul: ['온글', 'ON-GEUL'], babsang: ['밥상머리', 'BABSANGMEORI'], stay: ['STAYFINDER', 'STAYFINDER'], ncp: ['NCP 3-TIER', 'NCP 3-TIER'] }).forEach(([k, t]) => { D['st_' + k] = (g, w, h, l) => { bg(g, w, h, '#f8efdc'); g.fillStyle = '#2b2018'; line(g, t[l ? 1 : 0], w / 2, h * .53, w * .84, h * .62, DH); }; });
for (const k in CAB) D['cab_' + k] = (g, w, h, l) => { const [t, b, c, f] = CAB[k]; bg(g, w, h, b); g.fillStyle = c; g.shadowColor = c; g.shadowBlur = h * .1; line(g, typeof t === 'function' ? t(l) : t, w / 2, h * .53, w * .9, h * .7, f); };

const PHO = { club1: 'club-dgjam', club2: 'club-vote', club3: 'club-outdoor', club4: 'club-booth', club5: 'club-work', club6: 'club-playx4', poster: 'club-poster', poster2: 'club-art', arc1: 'fate-1', arc2: 'cut-3', aw1: 'award-deskbas', aw2: 'award-du', aw3: 'award-league', aw4: 'award-pitch', aw5: 'award-team', work1: 'club-group' };
const SCR = { survive: 'survive-3', cut: 'cut-3', orc: 'orc-1', standoff: 'standoff-2', purify: 'purify-1', cook: 'cook-1', fate: 'fate-1', derby: 'derby-1', '3c': 'c3-1', billboard: 'survive-1', widget: 'widget-2', ongeul: 'ongeul-1', babsang: 'babsang-1', stay: 'stay-1', club: 'club-discord' };
const SCRD = {
  club2: (g, w, h) => code(g, w, h, 5), work: (g, w, h) => code(g, w, h, 11, '#101a17'),
  counter: (g, w, h, l) => { bg(g, w, h, '#0c1a2c'); g.fillStyle = '#9fd0ff'; line(g, l ? 'TODAY' : '오늘 손님', w / 2, h * .3, w * .8, h * .22, DH); g.fillStyle = '#fff'; line(g, l ? '1 cat' : '고양이 1', w / 2, h * .66, w * .8, h * .36, BH); },
  ncp: (g, w, h) => { bg(g, w, h, '#04120c'); g.fillStyle = '#7dffc0'; ['$ curl /api/posts', 'nginx     web   ok', 'lb        ->    was', 'express   jwt   ok', 'kms       decrypt', 'mysql     rows  ok', '200 OK'].forEach((t, i) => line(g, t, w * .07, h * (.13 + i * .125), w * .86, h * .085, 'ui-monospace, Menlo, monospace', { align: 'left', weight: 600 })); },
  office: (g, w, h, l) => { bg(g, w, h, '#f6f8fc'); g.fillStyle = '#16233f'; g.fillRect(0, 0, w, h * .14); g.fillStyle = '#fff'; line(g, l ? 'Applicant' : '지원자 정보', w * .05, h * .075, w * .5, h * .075, PR, { align: 'left', weight: 800 }); img('face-forced_smile').then(i => i && cover(g, i, w * .07, h * .27, h * .52, h * .52)); g.strokeStyle = '#16233f'; g.lineWidth = 3; g.strokeRect(w * .07, h * .27, h * .52, h * .52); g.fillStyle = '#16233f'; line(g, l ? 'Kang Yumin' : '강유민', w * .46, h * .36, w * .48, h * .16, BH, { align: 'left' }); line(g, l ? 'Game programmer' : '게임 프로그래머', w * .46, h * .54, w * .48, h * .085, PR, { align: 'left', weight: 700 }); g.fillStyle = '#d8322a'; line(g, l ? 'Interview in progress' : '면접 중', w * .46, h * .7, w * .48, h * .075, PR, { align: 'left', weight: 800 }); },
};
const CRT = new Set(['survive', 'cut', 'orc', 'standoff', 'purify', 'cook', 'fate', 'derby', '3c']);

const SVS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1. ); }';
const SFS = `varying vec2 vUv; uniform sampler2D map; uniform vec2 cr; uniform float k, crt, t, on, led;
  void main(){ vec2 u = ( vUv - .5 ) * cr + .5; float roll = 0.; if( crt > .5 ){ vec2 q = vUv - .5; u = ( q * ( 1. + dot( q, q ) * .10 ) ) * cr + .5; }
  vec3 c = texture2D( map, u ).rgb; if( crt > .5 ){ c *= .86 + .14 * sin( vUv.y * 560. ); vec2 e = smoothstep( vec2( 0. ), vec2( .02, .03 ), min( vUv, 1. - vUv ) ); c *= e.x * e.y; c *= .96 + .04 * sin( t * 60. ); c += vec3( .012, .014, .022 ); }
  if( led > .5 ){ vec2 g = fract( vUv * vec2( 320., 180. ) ) - .5; c *= 1.15 - .9 * dot( g, g ); }
  gl_FragColor = vec4( c * k * on, 1. ); }`;

export class Signs {
  constructor(scene, data, probes, { small }) {
    this.items = {}; this.time = { value: 0 }; this.small = small; this.group = new THREE.Group(); scene.add(this.group); this.videos = {}; const n = new THREE.Vector3();
    for (const q of data.quads) {
      const [kind, id] = [q.n.slice(0, 3), q.n.slice(4)]; const m = new THREE.Mesh(new THREE.PlaneGeometry(q.w, q.h)); m.position.set(q.p[0], q.p[2], -q.p[1]); m.quaternion.set(q.q[0], q.q[2], -q.q[1], q.q[3]); m.updateMatrix(); m.matrixAutoUpdate = false; this.group.add(m);
      const R = Math.min((small ? 1024 : 2048) / q.w, (small ? 1024 : 2048) / q.h, small ? 230 : (q.w < 1.3 ? 520 : 330)); const cv = document.createElement('canvas'); cv.width = Math.max(32, Math.round(q.w * R)); cv.height = Math.max(24, Math.round(q.h * R));
      const it = { kind, id, q, m, cv, g: cv.getContext('2d') }; const tx = it.tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = small ? 4 : 12;
      if (kind === 'SCR') m.material = new THREE.ShaderMaterial({ vertexShader: SVS, fragmentShader: SFS, uniforms: { map: { value: tx }, cr: { value: new THREE.Vector2(1, 1) }, k: { value: { billboard: .85, office: .62, ncp: 1.1 }[id] || (CRT.has(id) ? 1.5 : .95) }, crt: { value: CRT.has(id) ? 1 : 0 }, led: { value: id === 'billboard' ? 1 : 0 }, t: this.time, on: { value: 1 } } });
      else {
        const mat = m.material = new THREE.MeshBasicMaterial({ map: tx, transparent: id === 'insert' }); 
        if (q.e) mat.color.setScalar(.34 + .16 * Math.min(q.e, 7) * (id === 'insert' ? .6 : 1)); else { n.set(0, 0, 1).applyQuaternion(m.quaternion); probeIrr(probes(m.position.x + n.x * .5, m.position.z + n.z * .5), n, mat.color); { const a = probes(m.position.x + n.x * .9, m.position.z + n.z * .9), c = mat.color; c.setRGB(Math.max(c.r, a[0] * .7), Math.max(c.g, a[1] * .7), Math.max(c.b, a[2] * .7)).multiplyScalar(1.05).addScalar(.02); } }
      }
      this.items[q.n] = it;
    }
  }
  async draw(lang) {
    await img('face-forced_smile'); const jobs = [];
    for (const k in this.items) {
      const { kind, id, cv, g, tx } = this.items[k], w = cv.width, h = cv.height; g.save(); g.shadowBlur = 0;
      if (kind === 'SGN') { if (D[id]) D[id](g, w, h, lang); else { bg(g, w, h, '#333'); } jobs.push(Promise.resolve().then(() => { tx.needsUpdate = true; })); }
      else if (kind === 'SCR' && SCRD[id]) { SCRD[id](g, w, h, lang); jobs.push(Promise.resolve().then(() => { tx.needsUpdate = true; })); }
      else if (!this.items[k].done) { this.items[k].done = 1; const src = kind === 'PHO' ? PHO[id] : SCR[id]; jobs.push(img(src).then(i => { if (kind === 'PHO') { bg(g, w, h, '#fbfbf9'); const b = Math.min(w, h) * .045; cover(g, i, b, b, w - b * 2, h - b * 2); } else { bg(g, w, h, '#05070c'); cover(g, i, 0, 0, w, h); } tx.needsUpdate = true; })); }
      g.restore();
    }
    await Promise.all(jobs);
  }
  /** 가까이 갔을 때만 영상 재생 */
  video(name, targets, play) {
    if (this.small) return; let v = this.videos[name];
    if (!v) { if (!play) return; const el = document.createElement('video'); Object.assign(el, { muted: true, loop: true, playsInline: true, preload: 'auto', src: url(`m/${name}.mp4`) }); const t = new THREE.VideoTexture(el); t.colorSpace = THREE.SRGBColorSpace; v = this.videos[name] = { el, t }; el.addEventListener('playing', () => { for (const id of targets) { const it = this.items['SCR_' + id], U = it.m.material.uniforms; const a = el.videoWidth / el.videoHeight, b = it.q.w / it.q.h; U.cr.value.set(a > b ? b / a : 1, a > b ? 1 : a / b); U.map.value = t; } }, { once: true }); }
    if (play && v.el.paused) v.el.play().catch(() => {}); else if (!play && !v.el.paused) v.el.pause();
  }
  update(t) { this.time.value = t; const f = Math.sin(t * 7.3) * Math.sin(t * 2.1) > .93 ? .35 : 1; this.items.SGN_vert.m.material.color.setScalar(1.14 * f); this.items.SGN_insert.m.material.opacity = .72 + .28 * Math.sin(t * 2.4); }
}
