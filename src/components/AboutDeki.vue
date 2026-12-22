<script setup lang="ts">
defineProps<{ revealProgress: number }>();

const profile = [
  { key: 'name', label: 'Họ và tên', value: 'Nguyễn Anh Đạt' },
  { key: 'age', label: 'Tuổi', value: '22 Tuổi' },
  { key: 'education', label: 'Hiện tại', value: 'Sinh viên', detail: 'Đại học Công nghiệp Hà Nội' },
  { key: 'skills', label: 'Kỹ năng', value: 'React, Node.js, Spring\u00a0Boot', detail: 'Java, SQL, Docker, Three.js' },
];

// x / y in %, size in px, seconds per drift
const lanterns = [
  [9, 24, 40, 9], [21, 9, 26, 12], [30, 34, 20, 10], [70, 14, 24, 11], [81, 25, 34, 8], [92, 10, 44, 13], [62, 8, 18, 10],
] as const;
</script>

<template>
  <section class="deki-about" aria-label="Gặp Deki">
    <div class="about-sky" aria-hidden="true">
      <div class="about-stars" />
      <div class="about-moon" />
      <svg class="about-clouds" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
        <defs>
          <g id="about-cloud" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="round">
            <path d="M0 80H230M46 98H176" />
            <path d="M34 80a30 30 0 1 1 30-30a17 17 0 1 1-17-17" />
            <path d="M74 80a46 46 0 1 1 84-26a28 28 0 1 1-28-28a14 14 0 1 1-14 14" />
            <path d="M160 80a26 26 0 1 0 26-34a14 14 0 1 0 12 16" />
          </g>
        </defs>
        <use href="#about-cloud" x="330" y="150" />
        <use href="#about-cloud" x="960" y="235" />
        <use href="#about-cloud" transform="translate(90 300) scale(.6)" />
        <use href="#about-cloud" transform="translate(1270 130) scale(.8)" />
      </svg>
      <svg class="about-hills" viewBox="0 0 1600 420" preserveAspectRatio="xMidYMax slice">
        <defs><linearGradient id="about-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#0e1330" /><stop offset="1" stop-color="#0b0b0d" /></linearGradient></defs>
        <path fill="#27346f" d="M0 190C120 150 190 60 290 90S430 200 540 150 700 40 820 80s170 110 290 70 170-120 280-70 150 80 210 60V420H0Z" />
        <path fill="#1a2351" d="M0 250c110-60 220-70 330-20s190 60 310 10 230-50 350 0 220 40 330-10 190-40 280 0V420H0Z" />
        <path fill="url(#about-ground)" d="M0 320c180-50 340-40 520-14s380 20 560-10 360-34 520 14V420H0Z" />
      </svg>
      <div class="about-lanterns">
        <i v-for="([x, y, size, seconds], index) in lanterns" :key="index" :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDuration: `${seconds}s`, animationDelay: `${-index * 1.7}s` }" />
      </div>
    </div>

    <div class="about-orbit" aria-hidden="true" />
    <div
      data-scene="about"
      class="scene-window about-model"
      role="img"
      aria-label="Deki đứng trên bệ ở giữa màn hình, sáng dần từ bóng trăng sang màu thật khi cuộn."
    >
      <span class="scene-fallback">Deki · Người bạn đồng hành của Đạt</span>
    </div>

    <dl class="about-facts" aria-label="Thông tin về Nguyễn Anh Đạt">
      <div
        v-for="(item, index) in profile"
        :key="item.key"
        class="about-fact"
        :class="['about-fact-' + item.key, { 'about-fact-hidden': revealProgress < 0.8 * (index + 1) / profile.length }]"
      >
        <dt><span class="about-fact-number">0{{ index + 1 }}</span>{{ item.label }}</dt>
        <dd>{{ item.value }}<span v-if="item.detail" class="about-fact-detail">{{ item.detail }}</span></dd>
      </div>
    </dl>

  </section>
</template>

<style scoped>
.deki-about { position: relative; width: 100%; max-width: none; height: 100%; min-height: 560px; color: var(--color-portfolio-ink); overflow: hidden; }
.about-sky { position: absolute; inset: 0; overflow: hidden; background: linear-gradient(#0b1030, #1b2560 58%, #3a3a78 82%); pointer-events: none; }
.about-sky > * { position: absolute; }
.about-stars { inset: 0 0 40%; opacity: .7; background-image: radial-gradient(1.5px 1.5px at 22px 34px, #fff, transparent), radial-gradient(1px 1px at 128px 92px, #ffe6b8, transparent), radial-gradient(1.5px 1.5px at 206px 160px, #cfd8ff, transparent), radial-gradient(1px 1px at 78px 190px, #fff, transparent); background-size: 250px 220px; }
.about-moon { top: 7%; left: 50%; width: min(66vh, 78vw); aspect-ratio: 1; margin-left: calc(min(66vh, 78vw) / -2); border-radius: 50%; background: radial-gradient(circle at 42% 38%, #fff6dd, #f8dfa8 62%, #eec27c); box-shadow: 0 0 90px 20px #f6cf8a55, 0 0 240px 80px #f0b8662e; }
.about-clouds { inset: 0; width: 100%; height: 100%; color: #8e9be0; opacity: .5; }
.about-hills { left: 0; bottom: -1px; width: 100%; height: 44%; overflow: visible; }
.about-lanterns { inset: 0; }
.about-lanterns i { position: absolute; aspect-ratio: 4 / 5; border-radius: 46% 46% 30% 30% / 40% 40% 18% 18%; background: radial-gradient(ellipse at 50% 88%, #fff0b8, #ffab45 45%, #d9481f); box-shadow: 0 0 26px 6px #ff9a3c66; }
@media (prefers-reduced-motion: no-preference) {
  .about-lanterns i { animation: about-drift 10s ease-in-out infinite alternate; }
  @keyframes about-drift { from { transform: translate(-6px, 14px) rotate(-3deg); } to { transform: translate(8px, -18px) rotate(3deg); } }
}
.about-model { position: absolute; top: 3%; left: 0; width: 100%; height: 91%; cursor: default; }
.about-orbit { position: absolute; top: 80%; left: 50%; width: min(60vw, 760px); height: 130px; transform: translateX(-50%); background: radial-gradient(closest-side, #ffb0525e, transparent); pointer-events: none; }
.about-facts { position: absolute; z-index: 13; inset: 0; pointer-events: none; }
.about-fact { position: absolute; width: min(22vw, 340px); padding-top: 16px; border-top: 1px solid #ffc87066; }
@media (prefers-reduced-motion: no-preference) {
  .about-fact { transition: opacity 180ms ease-out, transform 180ms ease-out; }
  .about-fact-hidden { visibility: hidden; opacity: 0; transform: translateY(12px); }
}
.about-fact::after { content: ''; position: absolute; top: -3px; width: 5px; height: 5px; background: #ffc870; border-radius: 50%; box-shadow: 0 0 12px #ffb052; }
.about-fact-name, .about-fact-age { left: clamp(32px, 5vw, 110px); }
.about-fact-education, .about-fact-skills { right: clamp(32px, 5vw, 110px); }
.about-fact-name, .about-fact-education { top: 43%; }
.about-fact-age, .about-fact-skills { top: 65%; }
.about-fact-name::after, .about-fact-age::after { right: 0; }
.about-fact-education::after, .about-fact-skills::after { left: 0; }
.about-fact dt { display: flex; align-items: center; gap: 12px; color: var(--color-portfolio-muted); font: 10px var(--font-mono); text-transform: uppercase; letter-spacing: .15em; }
.about-fact-number { color: #ffc870; font-size: 9px; }
.about-fact dd { margin: 13px 0 0; font-size: clamp(19px, 2vw, 29px); line-height: 1.4; font-weight: 500; letter-spacing: -.035em; }
.about-fact-age dd { color: var(--color-portfolio-muted); font-size: clamp(18px, 1.7vw, 24px); }
.about-fact-detail { display: block; max-width: 290px; margin-top: 7px; font-size: clamp(15px, 1.5vw, 21px); line-height: 1.5; font-weight: 400; letter-spacing: -.02em; color: var(--color-portfolio-muted); }
@media (max-width: 800px) {
  .about-model { top: 4%; height: 60%; }
  .about-orbit { top: 54%; width: 90vw; height: 80px; }
  .about-moon { top: 9%; }
  .about-lanterns i { scale: .7; }
  .about-hills { height: 52%; }
  .about-facts { inset: auto 24px 72px; display: grid; grid-template-columns: 1fr 1fr; gap: 20px 24px; }
  .about-fact { position: relative; top: auto; left: auto; right: auto; width: auto; min-width: 0; padding-top: 12px; }
  .about-fact-name { order: 0; }
  .about-fact-age { order: 1; }
  .about-fact-education { order: 2; }
  .about-fact-skills { order: 3; }
  .about-fact::after { left: 0; right: auto; }
  .about-fact dt { font-size: 8px; letter-spacing: .1em; gap: 7px; }
  .about-fact dd, .about-fact-age dd { margin-top: 9px; font-size: 17px; }
  .about-fact-detail { font-size: 13px; margin-top: 3px; }
}
@media (max-height: 700px) {
  .deki-about { min-height: 0; }
  .about-fact { padding-top: 10px; }
  .about-fact dd { font-size: 19px; margin-top: 8px; }
  .about-fact-detail { font-size: 14px; }
}
@media (max-width: 800px) and (max-height: 700px) {
  .about-model { top: 8%; height: 48%; }
  .about-orbit { top: 52%; }
  .about-facts { bottom: 70px; gap: 12px 18px; }
  .about-fact dd, .about-fact-age dd { font-size: 15px; }
  .about-fact-detail { font-size: 12px; }
}
@media (prefers-reduced-motion: reduce) {
  .deki-about { min-height: 900px; }
}
</style>
