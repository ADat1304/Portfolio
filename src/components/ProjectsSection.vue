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
    summary: 'Ứng dụng web đọc PDF tiếng Anh, đánh dấu từ vựng ngay trên trang, dùng AI chuyển thành flashcard rồi ôn tập mỗi ngày theo lộ trình lặp lại ngắt quãng.',
    problem: 'Khi đọc tài liệu tiếng Anh, từ mới thường bị ghi rời rạc ở nhiều nơi và không có lịch ôn lại, nên học xong rất nhanh quên.',
    solution: 'Gộp cả quy trình vào một chỗ: trình đọc PDF có highlight, ghi chú và vẽ tay; Gemini hoặc OpenAI chuẩn hóa từ đã đánh dấu thành thẻ; thuật toán SM-2 xếp lịch ôn.',
    results: [
      'Đã triển khai thật: frontend trên Vercel, API FastAPI trên Render.',
      'Tự OCR file PDF scan, nhập file từ Google Drive, xuất thẻ ra Anki, Quizlet, CSV và Excel.',
      'Lộ trình ôn 1 → 3 → 7 → 14 → 30 → 60 ngày, tự dời lịch khi bỏ lỡ và nhắc học qua Web Push.',
      'Backend có 77 test tự động, giới hạn tần suất gọi API và migration bằng Alembic.'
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
    summary: 'Hệ thống nội bộ để giao việc, xếp lịch, chấm công, duyệt đơn và báo cáo hằng ngày cho thực tập sinh, chạy trên web và ứng dụng Android.',
    problem: 'Giao việc, đăng ký lịch làm, xin nghỉ và báo cáo hằng ngày cần nằm chung một nơi để người quản lý theo dõi và duyệt được ngay.',
    solution: 'Nhóm xây giao diện React với FullCalendar, API Express và SQL Server. Tôi phụ trách phần lớn giao diện, thông báo đẩy, bản Android và chức năng sao lưu dữ liệu.',
    results: [
      'Thông báo đẩy trên web và Android bằng OneSignal, xếp hàng và gửi lại khi lỗi bằng BullMQ và Redis.',
      'Đóng gói ứng dụng Android từ cùng mã nguồn React bằng Capacitor.',
      'Lịch làm việc, công việc kéo thả, đăng ký ca và nghỉ phép, giao diện tiếng Việt và tiếng Anh.',
      'Sao lưu và khôi phục dữ liệu từ trang quản trị; nhóm tích hợp thêm Gemini để phân tích báo cáo và hiệu suất.'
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
    summary: 'Hệ thống quản lý quán café gồm bán hàng tại bàn, sản phẩm, nhân viên và báo cáo doanh thu, với backend tách thành các microservice.',
    problem: 'Bán hàng, kho sản phẩm và nhân viên là các nghiệp vụ khác nhau nhưng phải dùng chung dữ liệu và phân quyền rõ giữa quản lý với nhân viên.',
    solution: 'Tách backend thành ba dịch vụ người dùng, sản phẩm và đơn hàng, đứng sau một API Gateway; giao diện React gọi qua một cổng duy nhất.',
    results: [
      'Ba microservice Quarkus và một API Gateway có giới hạn tần suất truy cập.',
      'Đăng nhập bằng JWT, phân quyền ADMIN và USER trên từng API.',
      'Tự thu thập dữ liệu sản phẩm mẫu bằng Jsoup, chạy theo lịch hằng ngày.',
      'Giao diện có tổng quan, bán hàng, sản phẩm, nhân viên và báo cáo doanh thu.'
    ],
    tags: ['Java', 'Quarkus', 'React', 'MySQL', 'JWT', 'Microservices'],
    githubUrl: 'https://github.com/ADat1304/Project_cafe',
    featuredImg: 'linear-gradient(135deg, #0d2a22 40%, #10b981 130%)',
    icon: Coffee
  },
  {
    id: 'portfolio',
    title: 'Portfolio 3D — Bom',
    category: 'Dự án cá nhân · Web 3D',
    role: 'Thiết kế & Lập trình',
    year: '2026',
    summary: 'Chính trang web bạn đang xem: nhân vật Bom gõ phím, vẫy tay trong căn phòng 3D và chuyển cảnh theo nhịp cuộn chuột.',
    problem: 'Portfolio dạng văn bản khó để lại ấn tượng, còn trang 3D thì dễ nặng và khó dùng trên điện thoại.',
    solution: 'Dựng cảnh và hoạt hình trong Blender, nén mô hình bằng Draco, tự viết shader và nối toàn bộ chuyển cảnh vào thanh cuộn bằng GSAP.',
    results: [
      'Căn phòng cùng hai hoạt hình gõ phím và vẫy tay gói trong khoảng 2 MB.',
      'Hiệu ứng thắp đèn và chuyển cảnh viết bằng GLSL, chạy theo vị trí cuộn.',
      'Có bố cục riêng cho điện thoại và chế độ giảm chuyển động.'
    ],
    tags: ['Vue 3', 'Three.js', 'Blender', 'GLSL', 'GSAP'],
    githubUrl: 'https://github.com/ADat1304/Portfolio',
    featuredImg: 'url(/images/portfolio.webp) center / cover'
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
    <div class="projects-stars" aria-hidden="true" />
    <svg class="projects-hills" viewBox="0 0 1600 420" preserveAspectRatio="none" aria-hidden="true">
      <defs><linearGradient id="projects-ground" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#141b44" /><stop offset="1" stop-color="#101012" /></linearGradient></defs>
      <path fill="#27346f" d="M0 50C270 0 480 10 660 50S1140 90 1300 40 1500 10 1600 60V420H0Z" />
      <path fill="url(#projects-ground)" d="M0 150c160-34 340-60 520-14s380 20 560-10 360-34 520 14V420H0Z" />
    </svg>
    <div class="projects-lanterns" aria-hidden="true">
      <i v-for="([x, y, size], index) in lanterns" :key="index" :style="{ left: `${x}%`, top: `${y}%`, width: `${size}px`, animationDelay: `${-index * 2.3}s` }" />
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

        <SlantedBanner copy="Selected Works" variant="red" rotation="-5deg" size="md" />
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

            <span class="text-xs font-semibold text-portfolio-accent group-hover:underline flex items-center gap-1">
              Xem Case Study &rarr;
            </span>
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
.projects-stars { position: absolute; inset: 0 0 160px; opacity: .6; background-image: radial-gradient(1.5px 1.5px at 22px 34px, #fff, transparent), radial-gradient(1px 1px at 128px 92px, #ffe6b8, transparent), radial-gradient(1.5px 1.5px at 206px 160px, #cfd8ff, transparent); background-size: 250px 220px; }
.projects-hills { position: absolute; left: 0; bottom: -1px; width: 100%; height: 200px; }
.projects-lanterns { position: absolute; inset: 0 0 auto; height: 200px; pointer-events: none; }
.projects-lanterns i { position: absolute; aspect-ratio: 4 / 5; border-radius: 46% 46% 30% 30% / 40% 40% 18% 18%; background: radial-gradient(ellipse at 50% 88%, #fff0b8, #ffab45 45%, #d9481f); box-shadow: 0 0 26px 6px #ff9a3c66; }
@media (prefers-reduced-motion: no-preference) {
  .projects-lanterns i { animation: projects-drift 10s ease-in-out infinite alternate; }
  @keyframes projects-drift { from { transform: translate(-6px, 14px) rotate(-3deg); } to { transform: translate(8px, -18px) rotate(3deg); } }
}
@media (max-width: 800px) {
  .projects-lanterns { height: 80px; }
  .projects-lanterns i { scale: .6; }
}
.pocket-notch-left {
  transform: rotate(90deg) scaleY(-1);
}
.pocket-notch-top {
  transform: rotate(90deg) scaleX(-1);
}
</style>
