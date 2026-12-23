import { fileURLToPath } from 'node:url';
// 결과물은 저장소 루트로 나감 (GitHub Pages가 main 루트를 그대로 띄움)
// three가 같이 묶는 압축 해제기 세 벌은 안 씀 (public/draco 한 벌만 씀)
const dropDraco = { name: 'drop-draco', generateBundle(_, b) { for (const k in b) if (/draco_/.test(k)) delete b[k]; } };
export default {
  plugins: [dropDraco],
  root: fileURLToPath(new URL('.', import.meta.url)),
  base: './',
  resolve: { preserveSymlinks: true },
  server: { port: 5199, strictPort: true, fs: { strict: false } },
  build: { outDir: process.env.OUT || '../', emptyOutDir: false, assetsDir: 'w', target: 'es2022', chunkSizeWarningLimit: 1500 },
};
