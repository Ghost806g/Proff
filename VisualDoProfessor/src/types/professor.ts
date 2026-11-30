export type EstadoAvatar =
  | "explicando"
  | "pensando"
  | "escrevendo"
  | "celebrando"
  | "incentivando"
  | "pesquisando"
  | "ouvindo";

export type AcaoRapidaPedagogica =
  | "analogia"
  | "desenhar_lousa"
  | "exemplo_codigo"
  | "passar_quiz"
  | "resumo_rapido";

export type ModoCerebro = "hybrid" | "local" | "cloud";
export type FitaNuvemId = "gemini" | "openrouter" | "openai" | "groq" | "claude";

export interface QuizLousa {
  pergunta: string;
  alternativas: string[];
  correta_indice: number;
  explicacao: string;
}

export interface QuestaoSimulado {
  id: string;
  numero: number;
  tema: string;
  dificuldade: string;
  enunciado: string;
  codigo_c: string;
  alternativas: string[];
  correta_indice: number;
  explicacao: string;
  fonte: string;
}

export interface SlideRealItem {
  numero: number;
  pagina_original: number;
  titulo: string;
  resumo_texto: string;
  arquivo_png: string;
  imagem_url: string;
  pdf_url: string;
  origem: string;
  eh_pdf_original: boolean;
  google_slides_url?: string;
}

export interface ImagemIlustrativaItem {
  titulo: string;
  topico_wiki: string;
  descricao: string;
  imagem_url: string;
  pagina_url: string;
  fonte: string;
}

export interface LousaConteudo {
  titulo: string;
  subtitulo: string;
  markdown: string;
  codigo: string;
  linguagem_codigo: string;
  diagrama_mermaid: string;
  quiz?: QuizLousa | null;
}

export interface FonteCitada {
  titulo: string;
  fonte: string;
  url: string;
  trecho: string;
  confianca: number;
}

export interface RespostaProfessor {
  fala: string;
  expressao: EstadoAvatar;
  lousa: LousaConteudo;
  fontes: FonteCitada[];
  sugestoes_proximos_passos: string[];
  provedor_usado: string;
  modelo_usado: string;
  tarefa_classificada: string;
  observacao_sistema: string;
}

export interface ModuloMateria {
  id: string;
  ordem: number;
  titulo: string;
  resumo: string;
  objetivos: string[];
  topicos: string[];
  diagrama_padrao: string;
  exemplo_codigo: string;
  linguagem_codigo: string;
  arquivo_conteudo: string;
  quiz_inicial?: QuizLousa | null;
}

export interface ProgressoMateria {
  materia_id: string;
  modulos_visitados: string[];
  quizzes_tentados: number;
  quizzes_acertos: number;
}

export interface Materia {
  id: string;
  codigo: string;
  nome: string;
  descricao: string;
  icone: string;
  cor: string;
  fontes_biblioteca: {
    github_repos: string[];
    wikipedia_topicos: string[];
    kiwix_keywords: string[];
  };
  modulos: ModuloMateria[];
  progresso: ProgressoMateria;
}

export interface MensagemSala {
  id: number;
  role: "user" | "assistant";
  content: string;
  modulo_id?: string | null;
  expressao?: EstadoAvatar;
  provedor?: string;
  modelo?: string;
  fontes?: FonteCitada[];
  sugestoes?: string[];
  observacao_sistema?: string;
  criado_em?: string;
}

export interface QuadroHistorico {
  id: number;
  modulo_id?: string | null;
  lousa: LousaConteudo;
  criado_em?: string;
}

export interface StatusPlugin {
  id: string;
  nome: string;
  ativo: boolean;
  disponivel: boolean;
  offline_capaz: boolean;
  total_documentos: number;
  detalhes: string;
}

export interface DocumentoBiblioteca {
  id: string;
  titulo: string;
  conteudo: string;
  resumo: string;
  fonte: string;
  url: string;
  confianca: number;
  materia_id?: string | null;
}

export interface ResultadoBuscaBiblioteca {
  documento: DocumentoBiblioteca;
  score: number;
  trecho: string;
}

export interface ConfigSegura {
  brain_mode: ModoCerebro;
  ollama_base_url: string;
  ollama_chat_model: string;
  ollama_embed_model: string;
  cloud_tape: FitaNuvemId;
  gemini_model: string;
  gemini_configurada: boolean;
  gemini_api_key_mascara: string;
  openrouter_model: string;
  openrouter_configurada: boolean;
  openrouter_api_key_mascara: string;
  openai_model: string;
  openai_configurada: boolean;
  openai_api_key_mascara: string;
  groq_model: string;
  groq_configurada: boolean;
  groq_api_key_mascara: string;
  claude_model: string;
  claude_configurada: boolean;
  claude_api_key_mascara: string;
  kiwix_base_url: string;
  github_token_configurado: boolean;
  github_token_mascara: string;
}

export interface StatusTocaFitas {
  modo: ModoCerebro;
  fita_nuvem_ativa: FitaNuvemId;
  deck_local: {
    online: boolean;
    base_url: string;
    modelos: Array<{ name: string; size_gb: number }>;
    chat_selecionado: string | null;
    embed_selecionado: string | null;
  };
  deck_nuvem: Array<{
    id: FitaNuvemId;
    nome: string;
    ativa: boolean;
    configurada: boolean;
    modelo: string;
  }>;
}

export interface ConfigPayloadCompleto {
  config: ConfigSegura;
  status_toca_fitas: StatusTocaFitas;
}

export interface ResultadoExecucaoCodigo {
  sucesso: boolean;
  linguagem: string;
  compilador: string;
  stdout: string;
  stderr: string;
  codigo_saida: number;
  tempo_ms: number;
}

export interface HistoricoSimuladoItem {
  id: number;
  modo: "treino" | "prova" | string;
  acertos: number;
  total_questoes: number;
  nota_10: number;
  percentual: number;
  tempo_segundos: number;
  temas_revisar: string[];
  criado_em: string;
}


