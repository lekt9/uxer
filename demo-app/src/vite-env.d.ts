/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_OR_PROJECT_KEY?: string
  readonly VITE_OR_INGEST?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
