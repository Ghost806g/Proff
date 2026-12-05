import type {
  AcaoRapidaPedagogica,
  ConfigPayloadCompleto,
  EstadoAvatar,
  HistoricoSimuladoItem,
  ImagemIlustrativaItem,
  LousaConteudo,
  Materia,
  MensagemSala,
  ModuloMateria,
  ProgressoMateria,
  QuadroHistorico,
  QuestaoSimulado,
  RespostaProfessor,
  ResultadoBuscaBiblioteca,
  ResultadoExecucaoCodigo,
  SlideRealItem,
  StatusPlugin,
} from "../types/professor";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) || "";

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${API_BASE}${url}`, {
    cache: "no-store",
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!resp.ok) {
    let detalhe = `Erro HTTP ${resp.status}`;
    try {
      const body = await resp.json();
      if (body?.detail) {
        detalhe = String(body.detail);
      }
    } catch {
      // mantém detalhe padrão
    }
    throw new Error(detalhe);
  }
  return (await resp.json()) as T;
}

export const api = {
  async listarMaterias(sessaoId = "padrao"): Promise<Materia[]> {
    const data = await requestJson<{ materias: Materia[] }>(
      `/api/materias?sessao_id=${encodeURIComponent(sessaoId)}`
    );
    return data.materias;
  },

  async obterSimulado(materiaId: string): Promise<{
    materia_id: string;
    titulo: string;
    total_questoes: number;
    questoes: QuestaoSimulado[];
  }> {
    return requestJson(
      `/api/materias/${encodeURIComponent(materiaId)}/simulado`
    );
  },

  async obterApostilaCompleta(materiaId: string): Promise<{
    materia: Materia;
    modulos_completos: Array<ModuloMateria & { conteudo_markdown: string }>;
    questoes_simulado: QuestaoSimulado[];
  }> {
    return requestJson(
      `/api/materias/${encodeURIComponent(materiaId)}/apostila`
    );
  },

  async obterSlidesModulo(
    materiaId: string,
    moduloId: string
  ): Promise<{
    materia_id: string;
    modulo_id: string;
    total_slides: number;
    slides_reais: SlideRealItem[];
    imagens_ilustrativas: ImagemIlustrativaItem[];
  }> {
    return requestJson(
      `/api/slides/${encodeURIComponent(materiaId)}/${encodeURIComponent(
        moduloId
      )}`
    );
  },

  async importarPdfSlides(
    materiaId: string,
    moduloId: string,
    nomeArquivo: string,
    pdfBase64: string
  ): Promise<{
    materia_id: string;
    modulo_id: string;
    total_slides: number;
    slides_reais: SlideRealItem[];
  }> {
    return requestJson(
      `/api/slides/${encodeURIComponent(materiaId)}/${encodeURIComponent(
        moduloId
      )}/importar_pdf`,
      {
        method: "POST",
        body: JSON.stringify({
          nome_arquivo: nomeArquivo,
          pdf_base64: pdfBase64,
        }),
      }
    );
  },

  async abrirModulo(
    materiaId: string,
    moduloId: string,
    sessaoId = "padrao"
  ): Promise<{
    materia_id: string;
    modulo: ModuloMateria;
    conteudo_markdown: string;
    quadro_inicial: LousaConteudo;
    progresso: ProgressoMateria;
  }> {
    return requestJson(
      `/api/materias/${encodeURIComponent(materiaId)}/modulos/${encodeURIComponent(
        moduloId
      )}?sessao_id=${encodeURIComponent(sessaoId)}`
    );
  },

  async obterHistorico(
    materiaId: string,
    sessaoId = "padrao"
  ): Promise<{
    mensagens: MensagemSala[];
    quadros: QuadroHistorico[];
    progresso: ProgressoMateria;
  }> {
    return requestJson(
      `/api/aula/historico/${encodeURIComponent(
        materiaId
      )}?sessao_id=${encodeURIComponent(sessaoId)}`
    );
  },

  async limparHistorico(materiaId: string, sessaoId = "padrao"): Promise<void> {
    await requestJson(
      `/api/aula/historico/${encodeURIComponent(
        materiaId
      )}?sessao_id=${encodeURIComponent(sessaoId)}`,
      { method: "DELETE" }
    );
  },

  async perguntar(payload: {
    materia_id: string;
    modulo_id?: string | null;
    mensagem: string;
    sessao_id?: string;
    acao_rapida?: AcaoRapidaPedagogica | null;
  }): Promise<{
    resposta: RespostaProfessor;
    progresso: ProgressoMateria;
  }> {
    return requestJson("/api/aula/perguntar", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async registrarQuiz(payload: {
    materia_id: string;
    modulo_id?: string | null;
    sessao_id?: string;
    acertou: boolean;
  }): Promise<{
    progresso: ProgressoMateria;
    expressao_professor: EstadoAvatar;
  }> {
    return requestJson("/api/aula/quiz/responder", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async statusBiblioteca(): Promise<{
    plugins: StatusPlugin[];
    arquivos_zim: string[];
    pasta_zim: string;
  }> {
    return requestJson("/api/biblioteca/status");
  },

  async buscarBiblioteca(
    q: string,
    materiaId?: string,
    online = true
  ): Promise<ResultadoBuscaBiblioteca[]> {
    const params = new URLSearchParams({
      q,
      limite: "8",
      online: String(online),
    });
    if (materiaId) {
      params.set("materia_id", materiaId);
    }
    const data = await requestJson<{ resultados: ResultadoBuscaBiblioteca[] }>(
      `/api/biblioteca/buscar?${params.toString()}`
    );
    return data.resultados;
  },

  async sincronizarBiblioteca(materiaId: string): Promise<{
    materia_id: string;
    sincronizado: Record<string, number>;
    plugins: StatusPlugin[];
  }> {
    return requestJson(
      `/api/biblioteca/sincronizar/${encodeURIComponent(materiaId)}`,
      { method: "POST" }
    );
  },

  async obterConfigCerebro(): Promise<ConfigPayloadCompleto> {
    return requestJson("/api/cerebro/config");
  },

  async atualizarConfigCerebro(
    alteracoes: Record<string, unknown>
  ): Promise<ConfigPayloadCompleto> {
    return requestJson("/api/cerebro/config", {
      method: "POST",
      body: JSON.stringify(alteracoes),
    });
  },

  async executarCodigo(payload: {
    codigo: string;
    linguagem: string;
    entrada_stdin?: string;
  }): Promise<ResultadoExecucaoCodigo> {
    return requestJson("/api/codigo/executar", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async obterHistoricoSimulados(
    materiaId: string,
    sessaoId = "padrao"
  ): Promise<HistoricoSimuladoItem[]> {
    const data = await requestJson<{
      materia_id: string;
      historico: HistoricoSimuladoItem[];
    }>(
      `/api/materias/${encodeURIComponent(
        materiaId
      )}/simulado/historico?sessao_id=${encodeURIComponent(sessaoId)}`
    );
    return data.historico;
  },

  async salvarResultadoSimulado(
    materiaId: string,
    payload: {
      sessao_id?: string;
      modo: "treino" | "prova";
      acertos: number;
      total_questoes: number;
      tempo_segundos: number;
      temas_revisar: string[];
    }
  ): Promise<{
    registro: HistoricoSimuladoItem;
    historico: HistoricoSimuladoItem[];
  }> {
    return requestJson(
      `/api/materias/${encodeURIComponent(materiaId)}/simulado/resultado`,
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  },

  async exportarMarkdownVSCode(payload: {
    materia_id: string;
    modo: "modulo_atual" | "apostila_completa" | "simulado_20";
    modulo_id?: string | null;
    incluir_gabarito?: boolean;
  }): Promise<{
    ok: boolean;
    nome_arquivo: string;
    caminho_arquivo: string;
    conteudo_markdown: string;
  }> {
    return requestJson("/api/exportar/markdown", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },
};

