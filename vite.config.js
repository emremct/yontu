import {defineConfig} from 'vite'
export default defineConfig({base:'./',build:{target:'es2022',assetsInlineLimit:0,chunkSizeWarningLimit:2000},server:{port:5199,strictPort:true,host:true}})
