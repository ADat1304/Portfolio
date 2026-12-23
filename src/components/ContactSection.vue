<script setup lang="ts">
import { computed, ref } from 'vue';
import { Mail, Send, Check, Copy, Github } from 'lucide-vue-next';
import { sound } from '../utils/sound';
import SlantedBanner from './SlantedBanner.vue';

const email = 'datvit2k5@gmail.com';
const copyState = ref<'idle' | 'copied' | 'failed'>('idle');
const emptyForm = () => ({ name: '', email: '', subject: '', message: '', _honey: '' });
const form = ref(emptyForm());
const status = ref<'idle' | 'sending' | 'sent' | 'error'>('idle');

const copyEmail = async () => {
  try {
    await navigator.clipboard.writeText(email);
    sound.playPop();
    copyState.value = 'copied';
  } catch {
    copyState.value = 'failed';
  }
  setTimeout(() => { copyState.value = 'idle'; }, 2500);
};

const mailSubject = computed(() => form.value.subject || `Liên hệ từ ${form.value.name}`);
const mailto = computed(() => `mailto:${email}?subject=${encodeURIComponent(mailSubject.value)}&body=${encodeURIComponent(`${form.value.message}\n\n${form.value.name}`)}`);

// FormSubmit forwards the message to the inbox above. Its first message only triggers an activation email.
const submitForm = async () => {
  if (status.value === 'sending') return;
  status.value = 'sending';
  try {
    const response = await fetch(`https://formsubmit.co/ajax/${email}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ ...form.value, _subject: `[Portfolio] ${mailSubject.value}`, _template: 'table' }),
      signal: AbortSignal.timeout(20000),
    });
    // A refused message can still answer 200, with success: "false".
    const result = await response.json();
    if (!response.ok || String(result.success) !== 'true') throw new Error(result.message);
    sound.playWhoosh();
    form.value = emptyForm();
    status.value = 'sent';
  } catch (error) {
    console.warn('Contact form was not sent:', error);
    status.value = 'error';
  }
};

// x / y in %, size in px
const lanterns = [[52, 40, 26], [66, 18, 18], [79, 58, 32], [94, 30, 22]] as const;
</script>

<template>
  <section id="contact" class="contact-night relative pt-20 md:pt-28 overflow-hidden">
    <div class="night-stars" aria-hidden="true" />
    <div class="contact-moon" aria-hidden="true" />
    <svg class="contact-hills" viewBox="0 0 1600 420" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="contact-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#141b44" /><stop offset="1" stop-color="#0b0b0d" /></linearGradient></defs>
      <path fill="#27346f" d="M0 90C200 20 380 0 600 60S1040 130 1240 60 1500 20 1600 50V420H0Z" />
      <path fill="url(#contact-ground)" d="M0 190c180-50 340-40 520-14s380 20 560-10 360-34 520 14V420H0Z" />
    </svg>
    <div class="night-lanterns" aria-hidden="true">
      <i class="lantern" v-for="([x, y, size], index) in lanterns" :key="index" :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDelay: `${-index * 2.3}s` }" />
    </div>

    <div class="relative max-w-[1560px] mx-auto px-4 sm:px-6 lg:px-8">
      <!-- Section Header -->
      <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-6 mb-16 pb-6 border-b border-white/5">
        <div class="space-y-3 max-w-2xl">
          <div class="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-portfolio-glow/10 border border-portfolio-glow/20 text-portfolio-accent text-xs font-mono">
            <Mail class="w-3.5 h-3.5" />
            <span>Sẵn sàng kết nối & hợp tác</span>
          </div>
          <h2 class="text-3xl sm:text-4xl md:text-5xl font-black text-white tracking-tight">
            Liên Hệ & <span class="text-portfolio-accent">Kết Nối</span>
          </h2>
          <p class="text-portfolio-muted text-sm sm:text-base leading-relaxed">
            Bạn có cơ hội việc làm, dự án muốn hợp tác hay chỉ muốn trò chuyện? Cứ nhắn cho tôi nhé.
          </p>
        </div>
        <SlantedBanner copy="Let's Connect" class="self-start sm:self-auto" />
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-12 lg:gap-20 items-start">
        <!-- Contact facts, same label and gold-line format as the journey section -->
        <div>
          <h3 class="contact-name">Nguyễn Anh Đạt</h3>
          <dl class="contact-facts">
            <div class="contact-wide">
              <dt>Email</dt>
              <dd class="flex flex-wrap items-center gap-x-4 gap-y-2">
                <a :href="`mailto:${email}`" class="break-all hover:text-[#ffc870]">{{ email }}</a>
                <button type="button" class="contact-copy" @click="copyEmail">
                  <component :is="copyState === 'copied' ? Check : Copy" class="w-3.5 h-3.5" aria-hidden="true" />
                  <span aria-live="polite">{{ { idle: 'Sao chép', copied: 'Đã chép', failed: 'Không chép được' }[copyState] }}</span>
                </button>
              </dd>
            </div>
            <div>
              <dt>Quê quán</dt>
              <dd>Hà Tĩnh</dd>
            </div>
            <div>
              <dt>Hiện tại</dt>
              <dd>Hà Nội, Việt Nam</dd>
            </div>
            <div class="contact-wide">
              <dt>GitHub</dt>
              <dd>
                <a href="https://github.com/ADat1304" target="_blank" rel="noopener" class="inline-flex items-center gap-2 hover:text-[#ffc870]">
                  <Github class="w-4 h-4" aria-hidden="true" />ADat1304
                </a>
              </dd>
            </div>
          </dl>
        </div>

        <form class="contact-form" @submit.prevent="submitForm">
          <h3 class="text-xl font-bold text-white">Gửi lời nhắn</h3>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-5">
            <label>Họ và tên *<input v-model="form.name" type="text" required autocomplete="name" placeholder="Nguyễn Văn A" /></label>
            <label>Email của bạn *<input v-model="form.email" type="email" required autocomplete="email" placeholder="email@domain.com" /></label>
          </div>
          <label>Chủ đề<input v-model="form.subject" type="text" placeholder="Cơ hội việc làm, hợp tác..." /></label>
          <!-- Spam trap: people never see it, bots fill it in. -->
          <input v-model="form._honey" type="text" name="_honey" class="hidden!" tabindex="-1" autocomplete="off" aria-hidden="true" />
          <label>Nội dung *<textarea v-model="form.message" required rows="5" placeholder="Điều bạn muốn trao đổi cùng Đạt..." /></label>
          <button type="submit" class="contact-send" :disabled="status === 'sending'">
            <Send class="w-4 h-4" aria-hidden="true" />{{ status === 'sending' ? 'Đang gửi...' : 'Gửi lời nhắn' }}
          </button>
          <p class="text-sm" role="status">
            <span v-if="status === 'sent'" class="text-[#ffc870]">Đã gửi! Cảm ơn bạn, Đạt sẽ trả lời qua email.</span>
            <template v-else-if="status === 'error'">
              Chưa gửi được lời nhắn. Bạn thử lại, hoặc <a :href="mailto" class="text-[#ffc870] underline">gửi bằng ứng dụng email</a>.
            </template>
            <span v-else class="text-xs text-portfolio-muted">Lời nhắn được chuyển tới email của Đạt qua dịch vụ FormSubmit.</span>
          </p>
        </form>
      </div>

      <footer class="contact-footer">
        <span>&copy; 2026 Nguyễn Anh Đạt</span>
        <span>Xây dựng với Vue 3, Three.js & Blender</span>
      </footer>
    </div>
  </section>
</template>

<style scoped>
/* Starts on the colour the projects section ends with. */
.contact-night { color: var(--color-portfolio-ink); background: linear-gradient(#101012, #0b1030 300px, #1b2560 calc(100% - 200px)); }
.contact-moon { position: absolute; bottom: 90px; left: 50%; width: 340px; aspect-ratio: 1; margin-left: -170px; border-radius: 50%; background: radial-gradient(circle at 42% 38%, #fff6dd, #f8dfa8 62%, #eec27c); box-shadow: 0 0 90px 20px #f6cf8a55, 0 0 240px 80px #f0b8662e; }
.contact-hills { position: absolute; left: 0; bottom: -1px; width: 100%; height: 260px; }

.contact-name { font-size: clamp(24px, 2.4vw, 36px); font-weight: 600; letter-spacing: -.035em; }
.contact-facts { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; margin-top: 14px; padding-top: 20px; border-top: 1px solid #ffc87066; }
.contact-wide { grid-column: 1 / -1; }
.contact-facts dt { color: #ffc870; font: 10px var(--font-mono); text-transform: uppercase; letter-spacing: .12em; }
.contact-facts dd { margin-top: 6px; font-size: clamp(15px, 1.2vw, 19px); line-height: 1.4; font-weight: 500; letter-spacing: -.02em; }
.contact-copy { display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border: 1px solid #ffc87066; border-radius: 99px; color: #ffc870; font-size: 12px; letter-spacing: 0; cursor: pointer; }
.contact-copy:hover { background: #ffc8701a; }

.contact-form { display: grid; gap: 20px; padding: clamp(24px, 2.5vw, 36px); border: 1px solid #8e9be033; border-radius: 24px; background: #10173a; box-shadow: 0 20px 50px #0006; }
.contact-form label { display: grid; gap: 8px; color: #ffc870; font: 11px var(--font-mono); letter-spacing: .06em; }
.contact-form input, .contact-form textarea { width: 100%; padding: 12px 16px; border: 1px solid #8e9be040; border-radius: 14px; background: #0b1030; color: #fff; font: 15px var(--font-sans, inherit); letter-spacing: 0; resize: none; }
.contact-form ::placeholder { color: #8e9bc8; }
.contact-form input:focus, .contact-form textarea:focus { outline: 2px solid #ffc870; outline-offset: 1px; }
.contact-send { display: flex; align-items: center; justify-content: center; gap: 8px; padding: 13px; border-radius: 99px; background: var(--color-portfolio-action); color: #fff; font-size: 14px; font-weight: 600; cursor: pointer; }
.contact-send:hover { opacity: .92; }
.contact-send:disabled { opacity: .6; cursor: wait; }

.contact-footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 24px; margin-top: 380px; padding: 20px 0 28px; border-top: 1px solid #ffffff14; color: var(--color-portfolio-muted); font: 12px var(--font-mono); }
</style>
