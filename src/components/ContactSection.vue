<script setup lang="ts">
import { computed, ref } from 'vue';
import { useI18n } from 'vue-i18n';
import { Send } from 'lucide-vue-next';
import { sound } from '../utils/sound';
import QrTree from './QrTree.vue';

const email = 'datvit2k5@gmail.com';
// email-qr.svg encodes mailto:<email>; regenerate it when the email changes.
const emptyForm = () => ({ name: '', email: '', subject: '', message: '', _honey: '' });
const form = ref(emptyForm());
const status = ref<'idle' | 'sending' | 'sent' | 'unsure' | 'error'>('idle');

const { t } = useI18n();
const mailSubject = computed(() => form.value.subject || t('contact.from', { name: form.value.name }));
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
      // FormSubmit can deliver the message and still take over 20 s to answer.
      signal: AbortSignal.timeout(60000),
    });
    // A refused message can still answer 200, with success: "false".
    const result = await response.json();
    if (!response.ok || String(result.success) !== 'true') throw new Error(result.message);
    sound.playWhoosh();
    form.value = emptyForm();
    status.value = 'sent';
  } catch (error) {
    console.warn('Contact form was not sent:', error);
    status.value = error instanceof DOMException && error.name === 'TimeoutError' ? 'unsure' : 'error';
  }
};

// x / y in %, size in px
const lanterns = [[52, 40, 26], [66, 18, 18], [79, 58, 32], [94, 30, 22]] as const;
</script>

<template>
  <section id="contact" class="contact-night relative pt-20 md:pt-28 overflow-hidden">
    <div class="night-stars" aria-hidden="true" />
    <svg class="contact-hills" viewBox="0 0 1600 420" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="contact-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="var(--hill-near)" /><stop offset="1" stop-color="var(--color-portfolio-base)" /></linearGradient></defs>
      <path fill="var(--hill-far)" d="M0 90C200 20 380 0 600 60S1040 130 1240 60 1500 20 1600 50V420H0Z" />
      <path fill="url(#contact-ground)" d="M0 190c180-50 340-40 520-14s380 20 560-10 360-34 520 14V420H0Z" />
    </svg>
    <div class="night-lanterns" aria-hidden="true">
      <i class="lantern" v-for="([x, y, size], index) in lanterns" :key="index" :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDelay: `${-index * 2.3}s` }" />
    </div>

    <div class="relative max-w-[1560px] mx-auto px-4 sm:px-6 lg:px-8">
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-10 xl:gap-16 items-center max-w-[1240px] mx-auto">
        <QrTree :email="email" />

        <form class="contact-form" @submit.prevent="submitForm">
          <h2 class="text-xl font-bold text-portfolio-contrast">{{ $t('contact.title') }}</h2>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-5">
            <label>{{ $t('contact.name') }} *<input v-model="form.name" type="text" required autocomplete="name" :placeholder="$t('contact.namePlaceholder')" /></label>
            <label>{{ $t('contact.email') }} *<input v-model="form.email" type="email" required autocomplete="email" placeholder="email@domain.com" /></label>
          </div>
          <label>{{ $t('contact.subject') }}<input v-model="form.subject" type="text" :placeholder="$t('contact.subjectPlaceholder')" /></label>
          <!-- Spam trap: people never see it, bots fill it in. -->
          <input v-model="form._honey" type="text" name="_honey" class="hidden!" tabindex="-1" autocomplete="off" aria-hidden="true" />
          <label>{{ $t('contact.message') }} *<textarea v-model="form.message" required rows="5" :placeholder="$t('contact.messagePlaceholder')" /></label>
          <div class="relative">
            <i v-if="status === 'sending'" class="deki-runner" aria-hidden="true" />
            <button type="submit" class="contact-send w-full" :disabled="status === 'sending'">
              <Send class="w-4 h-4" aria-hidden="true" />{{ $t(status === 'sending' ? 'contact.sending' : 'contact.send') }}
            </button>
          </div>
          <p class="text-sm" role="status">
            <span v-if="status === 'sent'" class="text-(--gold)">{{ $t('contact.sent') }}</span>
            <i18n-t v-else-if="status === 'error' || status === 'unsure'" :keypath="status === 'error' ? 'contact.failed' : 'contact.unsure'" scope="global">
              <template #link><a :href="mailto" class="text-(--gold) underline">{{ $t('contact.failedLink') }}</a></template>
            </i18n-t>
            <span v-else class="text-xs text-portfolio-muted">{{ $t('contact.note') }}</span>
          </p>
        </form>
      </div>


      <footer class="contact-footer">
        <span>&copy; 2026 Nguyễn Anh Đạt</span>
        <span>{{ $t('contact.builtWith') }}</span>
      </footer>
    </div>
  </section>
</template>

<style scoped>
/* Starts on the colour the projects section ends with. The margin cancels html's scroll padding, so the menu lands with the whole tree in view. */
.contact-night { scroll-margin-top: -90px; color: var(--color-portfolio-ink); background: linear-gradient(var(--color-portfolio-base), var(--sky) 300px, var(--sky-low) calc(100% - 200px)); }
.contact-hills { position: absolute; left: 0; bottom: -1px; width: 100%; height: 260px; }

.contact-form { display: grid; gap: 20px; padding: clamp(24px, 2.5vw, 36px); border: 1px solid #8e9be033; border-radius: 24px; background: var(--panel); box-shadow: 0 20px 50px #0b103055; }
.contact-form label { display: grid; gap: 8px; color: var(--gold); font: 11px var(--font-mono); letter-spacing: .06em; }
.contact-form input, .contact-form textarea { width: 100%; padding: 12px 16px; border: 1px solid #8e9be040; border-radius: 14px; background: var(--field); color: var(--color-portfolio-contrast); font: 15px var(--font-sans, inherit); letter-spacing: 0; resize: none; }
.contact-form ::placeholder { color: var(--color-portfolio-subtle); }
.contact-form input:focus, .contact-form textarea:focus { outline: 2px solid var(--gold); outline-offset: 1px; }
.contact-send { display: flex; align-items: center; justify-content: center; gap: 8px; padding: 13px; border-radius: 99px; background: var(--color-portfolio-action); color: #fff; font-size: 14px; font-weight: 600; cursor: pointer; }
.contact-send:hover { opacity: .92; }
.contact-send:disabled { opacity: .6; cursor: wait; }

/* While a message is on its way, Deki carries it around the edge of the button, feet on the edge. The picture comes from scripts/deki-runner.html. */
.deki-runner { position: absolute; z-index: 1; left: calc(50% - 38px); bottom: calc(100% - 6px); width: 76px; height: 84px; background: url('../assets/deki-runner.webp') 0 0 / 1200% 100%; pointer-events: none; }
@media (prefers-reduced-motion: no-preference) {
  .deki-runner { offset-path: inset(0 round 99px); offset-anchor: 50% 93%; animation: deki-lap 5s linear infinite, deki-step .6s steps(12, jump-none) infinite; }
  @keyframes deki-lap { from { offset-distance: 0%; } to { offset-distance: 100%; } }
  @keyframes deki-step { to { background-position-x: 100%; } }
}

.contact-footer { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 8px 24px; margin-top: 200px; padding: 20px 0 28px; border-top: 1px solid color-mix(in srgb, var(--color-portfolio-contrast) 8%, transparent); color: var(--color-portfolio-muted); font: 12px var(--font-mono); }
</style>
