# Ghi chú kỹ thuật

Cách chạy, sửa và deploy trang portfolio. Mọi lệnh và đường dẫn đều tính từ thư mục gốc của repo.

## Công nghệ

| Phần | Dùng |
|---|---|
| Giao diện | Vue 3, TypeScript, Tailwind CSS 4 |
| 3D | Three.js, shader GLSL, model nén Draco |
| Chuyển động | GSAP ScrollTrigger, Lenis |
| Dựng model | Blender và script Python |
| Build, deploy | Vite, GitHub Actions, GitHub Pages |

## Chạy trên máy

Cần Node.js 22.12 trở lên (bản deploy dùng Node 24).

```sh
npm install
npm run dev      # mở http://localhost:5173
npm run build    # kiểm tra kiểu và build ra dist/
```

## Cấu trúc

```text
src/components/        các phần của trang
src/three/             cảnh 3D, vật liệu, shader, hoạt hình
src/assets/memories/   ảnh kỷ niệm ở phần Hành trình
src/model/             file Blender gốc
public/models/         model .glb đưa lên web
public/draco/          bộ giải nén model, không được xóa
scripts/               script dựng và xuất model
```

## Sửa nội dung

| Muốn sửa | Ở đâu |
|---|---|
| Thông tin cá nhân | `src/components/AboutDeki.vue` |
| Các chặng trong Hành trình | `src/components/TimelineSection.vue` |
| Dự án | `src/components/ProjectsSection.vue` |
| Email và form liên hệ | `src/components/ContactSection.vue` |

**Thêm ảnh kỷ niệm:** bỏ ảnh vào `src/assets/memories/highschool`, `university` hoặc `internship`. Mỗi chặng hiện tối đa 4 ảnh, xếp theo tên file.

**Đổi email nhận tin:** form gửi qua [Web3Forms](https://web3forms.com) (miễn phí 250 tin/tháng). Tạo access key mới bằng email mới, rồi thay `accessKey` trong `src/components/ContactSection.vue`.

## Sửa model 3D

Sửa file trong `src/model/`, rồi chạy script tương ứng từ thư mục gốc của repo. File `.blend` chỉ để ở `src/model/`, vì mọi thứ trong `public/` đều bị đưa lên web.

| Model | Lệnh |
|---|---|
| Căn phòng | `blender -b src/model/clay_workspace_animated.blend --python scripts/build_bom_workspace.py` |
| Deki đứng | `blender -b src/model/bom_character.blend --python scripts/export_bom_about.py` |
| Bệ sơn mài | `blender -b --python scripts/export_pedestal.py` |
| Ba công trình ở Hành trình | `blender -b --factory-startup --python scripts/export_timeline_models.py` |
| Dựng lại tòa Technosoft | `blender -b --factory-startup --python scripts/build_technosoft.py -- <font .ttf>` |

- `bom` trong tên file chính là nhân vật Deki.
- Dựng lại tòa Technosoft sẽ ghi đè `technosoft.blend`. Sau đó cần chạy tiếp lệnh xuất ba công trình.
- `export_pedestal.py` đang ghi cứng đường dẫn thư mục, cần sửa biến `ROOT` nếu chạy trên máy khác.
- Nếu dùng Blender bản Flatpak, hãy viết đường dẫn tuyệt đối.
- Hoạt hình gõ phím và vẫy tay có [hướng dẫn riêng](../animation-reference/WEB_ANIMATION.md).

## Deploy

Mỗi lần push vào `main`, GitHub Actions tự build và đưa trang lên GitHub Pages. Nếu đổi tên repo, sửa `/Portfolio/` trong `.github/workflows/deploy.yml` cho khớp.
