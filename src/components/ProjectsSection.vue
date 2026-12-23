<script setup lang="ts">
import { ref } from 'vue';
import { FolderGit2, ArrowUpRight, Sparkles, BookOpenText, CalendarDays, Coffee } from 'lucide-vue-next';
import ProjectModal, { type ProjectDetail } from './ProjectModal.vue';
import { sound } from '../utils/sound';
import Notch from './Notch.vue';
import SlantedBanner from './SlantedBanner.vue';

const selectedProject = ref<ProjectDetail | null>(null);
const isModalOpen = ref(false);

const projects: ProjectDetail[] = [
  {
    id: 'dekipdf',
    title: 'DekiPdf — Học tiếng Anh từ PDF',
    category: 'Dự án cá nhân · Đang chạy',
    role: 'Full-stack Developer',
    year: '2026',
    summary: 'Đọc PDF tiếng Anh, đánh dấu từ mới và để AI biến chúng thành flashcard ôn tập mỗi ngày.',
    results: [
      'AI tạo flashcard từ những từ đã đánh dấu trên PDF.',
      'Lịch ôn lặp lại ngắt quãng theo SM-2, có thông báo nhắc học.',
      'Đọc được PDF scan, xuất thẻ ra Anki, Quizlet và Excel.'
    ],
    tags: ['React', 'TypeScript', 'FastAPI', 'MySQL', 'Gemini / OpenAI', 'Docker'],
    demoUrl: 'https://deki-pdf.vercel.app',
    githubUrl: 'https://github.com/ADat1304/DekiPdf',
    featuredImg: 'linear-gradient(135deg, #232428 45%, #8a6a12 80%, #ffc93c 120%)',
    icon: BookOpenText
  },
  {
    id: 'intern-calendar',
    title: 'Intern Calendar — Quản lý thực tập sinh',
    category: 'Dự án thực tập · Nhóm',
    role: 'Full-stack, thiên về Frontend',
    year: '2026',
    summary: 'Hệ thống nội bộ giao việc, xếp lịch, chấm công và duyệt đơn cho thực tập sinh, trên web và Android.',
    results: [
      'Tôi phụ trách phần lớn giao diện, thông báo đẩy và bản Android.',
      'Thông báo gửi qua hàng đợi, tự gửi lại khi lỗi.',
      'Sao lưu và khôi phục dữ liệu ngay trên trang quản trị.'
    ],
    tags: ['React', 'Node.js', 'SQL Server', 'Redis / BullMQ', 'Capacitor', 'OneSignal', 'Gemini', 'Docker', 'AWS S3', 'Jenkins'],
    githubUrl: 'https://github.com/tunak7up/Calendar',
    featuredImg: 'linear-gradient(135deg, #101b3d 40%, #3b82f6 130%)',
    icon: CalendarDays
  },
  {
    id: 'cafe-manager',
    title: 'Café Manager — Quản lý quán café',
    category: 'Dự án nhóm',
    role: 'Backend chính',
    year: '2025 – 2026',
    summary: 'Quản lý bán hàng, sản phẩm, nhân viên và doanh thu của quán café.',
    results: [
      'Ba microservice Quarkus đứng sau một API Gateway.',
      'Đăng nhập JWT, phân quyền quản lý và nhân viên.',
      'Tự động cập nhật dữ liệu sản phẩm mẫu mỗi ngày.'
    ],
    tags: ['Java', 'Quarkus', 'React', 'MySQL', 'JWT', 'Microservices'],
    githubUrl: 'https://github.com/ADat1304/Project_cafe',
    featuredImg: 'linear-gradient(135deg, #0d2a22 40%, #10b981 130%)',
    icon: Coffee
  },
  {
    id: 'portfolio',
    title: 'Portfolio 3D — Deki',
    category: 'Dự án cá nhân · Web 3D',
    role: 'Thiết kế & Lập trình',
    year: '2026',
    summary: 'Trang web bạn đang xem, với nhân vật Deki trong căn phòng 3D chuyển cảnh theo nhịp cuộn.',
    results: [
      'Tự dựng cảnh và hoạt hình trong Blender.',
      'Hiệu ứng thắp đèn viết bằng GLSL, chạy theo vị trí cuộn.',
      'Căn phòng 3D và hai hoạt hình chỉ nặng khoảng 2 MB.'
    ],
    tags: ['Vue 3', 'Three.js', 'Blender', 'GLSL', 'GSAP'],
    githubUrl: 'https://github.com/ADat1304/Portfolio',
    featuredImg: `url(${import.meta.env.BASE_URL}images/portfolio.webp) center / cover`
  }
];

// x / y in %, size in px
const lanterns = [[56, 34, 22], [68, 62, 30], [80, 22, 18], [93, 48, 36]] as const;

const openProject = (proj: ProjectDetail) => {
  sound.playPop();
  selectedProject.value = proj;
  isModalOpen.value = true;
};

const closeModal = () => {
  isModalOpen.value = false;
  selectedProject.value = null;
};
</script>

<template>
  <section id="projects" class="projects-night relative pt-20 md:pt-28 pb-48 overflow-hidden">
    <div class="night-stars" aria-hidden="true" />
    <svg class="projects-hills" viewBox="0 0 1600 420" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="projects-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#141b44" /><stop offset="1" stop-color="#101012" /></linearGradient></defs>
      <path fill="#27346f" d="M0 50C270 0 480 10 660 50S1140 90 1300 40 1500 10 1600 60V420H0Z" />
      <path fill="url(#projects-ground)" d="M0 150c160-34 340-60 520-14s380 20 560-10 360-34 520 14V420H0Z" />
    </svg>
    <div class="night-lanterns" aria-hidden="true">
      <i class="lantern" v-for="([x, y, size], index) in lanterns" :key="index" :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDelay: `${-index * 2.3}s` }" />
    </div>

    <div class="relative max-w-[1560px] mx-auto px-4 sm:px-6 lg:px-8">
      
      <!-- Section Header -->
      <div class="flex flex-col sm:flex-row sm:items-end justify-between gap-6 mb-16 pb-6 border-b border-white/5">
        <div class="space-y-3 max-w-2xl text-left">
          <div class="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-portfolio-glow/10 border border-portfolio-glow/20 text-portfolio-accent text-xs font-mono">
            <FolderGit2 class="w-3.5 h-3.5" />
            <span>Sản phẩm thực tế & Đồ án học phần</span>
          </div>

          <h2 class="text-3xl sm:text-4xl md:text-5xl font-black text-white tracking-tight">
            Dự Án <span class="text-portfolio-accent">Tiêu Biểu</span>
          </h2>

          <p class="text-portfolio-muted text-sm sm:text-base leading-relaxed">
            Các sản phẩm tôi đã tâm huyết nghiên cứu, thiết kế và lập trình trong quá trình học tập tại trường Đại học.
          </p>
        </div>

        <SlantedBanner copy="Selected Works" class="self-start sm:self-auto" />
      </div>

      <!-- Projects Grid (Preview Cards with Signature Pocket Notch Button) -->
      <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-10">
        
        <div
          v-for="item in projects"
          :key="item.id"
          @click="openProject(item)"
          class="project-card group rounded-3xl p-6 sm:p-7 bg-[#10173a] hover:bg-[#161f4c] border border-[#8e9be0]/20 hover:border-[#ffc870]/50 transition-all duration-300 shadow-xl hover:shadow-2xl hover:shadow-[#ff9a3c]/10 flex flex-col justify-between cursor-pointer relative"
        >
          <div class="space-y-5">
            
            <!-- Graphic Preview Banner with Notch Pocket -->
            <div 
              class="project-image-box w-full h-48 sm:h-56 rounded-2xl p-6 flex flex-col justify-between relative overflow-hidden transition-transform duration-500 group-hover:scale-[1.01]"
              :style="{ background: item.featuredImg }"
            >
              <div class="absolute inset-0 bg-black/25"></div>
              <component :is="item.icon" v-if="item.icon" class="hidden sm:block absolute right-[12%] top-1/2 h-28 w-28 -translate-y-1/2 text-white/25" :stroke-width="1" aria-hidden="true" />
              
              <!-- Badges -->
              <div class="relative z-10 flex items-center justify-between">
                <span class="px-3 py-1 rounded-full text-[10px] font-mono font-bold bg-black/60 text-white backdrop-blur-md border border-white/10">
                  {{ item.category }}
                </span>
                <span class="text-xs font-mono text-white/90 bg-black/40 px-2.5 py-0.5 rounded backdrop-blur-sm">
                  {{ item.year }}
                </span>
              </div>

              <!-- Title inside image -->
              <div class="relative z-10 text-white text-lg sm:text-xl font-bold tracking-tight max-w-[80%] drop-shadow-md">
                {{ item.title }}
              </div>

              <!-- Corner Pocket with Notch & Circular Arrow Button -->
              <div class="pocket-container absolute bottom-0 right-0 z-20">
                <!-- Notch curves surrounding pocket -->
                <div class="pocket-notch-left absolute bottom-0 right-[46px] text-[#10173a] group-hover:text-[#161f4c] transition-colors">
                  <Notch size="14px" />
                </div>
                <div class="pocket-notch-top absolute bottom-[46px] right-0 text-[#10173a] group-hover:text-[#161f4c] transition-colors">
                  <Notch size="14px" />
                </div>

                <!-- Pocket corner base -->
                <div class="pocket-base bg-[#10173a] group-hover:bg-[#161f4c] pl-2.5 pt-2.5 rounded-tl-2xl transition-colors">
                  <div class="w-10 h-10 rounded-full bg-portfolio-glow text-portfolio-base flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform">
                    <ArrowUpRight :size="18" class="group-hover:rotate-45 transition-transform duration-200" />
                  </div>
                </div>
              </div>

            </div>

            <!-- Description -->
            <div class="space-y-2 text-left pt-1">
              <h3 class="text-xl font-bold text-white group-hover:text-portfolio-accent transition-colors">
                {{ item.title }}
              </h3>
              <p class="text-xs sm:text-sm text-portfolio-muted leading-relaxed line-clamp-2">
                {{ item.summary }}
              </p>
            </div>

            <!-- Key Metric snippet -->
            <div class="p-3 rounded-xl bg-white/[0.02] border border-white/5 flex items-center gap-2.5 text-xs text-portfolio-muted">
              <Sparkles class="w-4 h-4 text-portfolio-accent shrink-0" />
              <span class="line-clamp-1">{{ item.results[0] }}</span>
            </div>

          </div>

          <!-- Bottom Footer: Tags & Action -->
          <div class="mt-6 pt-4 border-t border-white/5 flex flex-wrap items-center justify-between gap-3">
            <div class="flex flex-wrap gap-1.5">
              <span
                v-for="tag in item.tags.slice(0, 3)"
                :key="tag"
                class="px-2.5 py-1 rounded-md text-[10px] font-mono bg-white/5 text-portfolio-muted border border-white/5"
              >
                {{ tag }}
              </span>
              <span v-if="item.tags.length > 3" class="text-[10px] text-portfolio-subtle font-mono self-center">
                +{{ item.tags.length - 3 }}
              </span>
            </div>

            <!-- Keyboard entry point; its click bubbles to the card. -->
            <button type="button" :aria-label="`Xem Case Study: ${item.title}`" class="text-xs font-semibold text-portfolio-accent group-hover:underline flex items-center gap-1 cursor-pointer">
              Xem Case Study &rarr;
            </button>
          </div>

        </div>

      </div>

    </div>


    <!-- Case study detail modal -->
    <ProjectModal
      :project="selectedProject"
      :is-open="isModalOpen"
      @close="closeModal"
    />
  </section>
</template>

<style scoped>
/* Continues the night scene of TimelineSection; ends on the contact section's colour. */
.projects-night { background: linear-gradient(#0b0b0d, #0b1030 320px, #1b2560 calc(100% - 160px)); }
.projects-hills { position: absolute; left: 0; bottom: -1px; width: 100%; height: 200px; }
.pocket-notch-left {
  transform: rotate(90deg) scaleY(-1);
}
.pocket-notch-top {
  transform: rotate(90deg) scaleX(-1);
}
</style>
