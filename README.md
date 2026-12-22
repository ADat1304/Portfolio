# Deki Portfolio — Vue 3 + Three.js

## Chạy dự án

```sh
npm install
npm run dev
npm run build
```

## Tài nguyên đang dùng

- `public/models/bom-workspace.glb`: phòng làm việc của Bom ở hero, hai animation `wave` / `typing`. Dựng lại bằng `blender -b src/model/clay_workspace_animated.blend --python scripts/build_bom_workspace.py` (nhân vật lấy từ `src/model/bom_character.blend`).
- `public/models/bom.glb`: Bom đứng thở ở phần giới thiệu, xuất bằng `scripts/export_bom_about.py`.
- `public/models/pedestal.glb`: bệ sơn mài ở phần giới thiệu, xuất bằng `scripts/export_pedestal.py`.
- `public/models/{ha-huy-tap-gate,haui-a1,technosoft}.glb`: ba tòa nhà ở phần hành trình, xuất bằng `scripts/export_timeline_models.py`.
- `public/draco/`: bộ giải mã model, cần giữ khi build/deploy.
- `src/model/`: file Blender nguồn để tiếp tục chỉnh sửa; đừng đặt trong `public/` vì mọi thứ ở đó đều được đưa lên web.

## Chỉnh sửa và xuất model

Mỗi model có một script xuất trong `scripts/`, cách chạy ghi ở đầu file. `clay_workspace_animated.blend` là phòng gốc mà `build_bom_workspace.py` đọc để dựng phòng của Bom, cần giữ lại. Xem [hướng dẫn animation](animation-reference/WEB_ANIMATION.md).

`dist/`, `.vite-cache/`, `artifacts/`, ảnh/báo cáo tọa độ animation và các bản sao `.blend1` là dữ liệu sinh ra, có thể dọn khi cần. `npm run build` sẽ tạo lại `dist/`.
