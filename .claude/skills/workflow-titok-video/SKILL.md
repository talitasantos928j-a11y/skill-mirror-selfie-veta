---
name: workflow-titok-video
description: Workflow universal multi-agente (OpenBot, Claude, Veta Code, Cursor, Antigravity, Codex) para criar vídeos de moda 9:16 no TikTok usando ShopAnalytics + MCP Veta IA — cria 1 agente especializado por etapa (Instalação, Produto+Vitrine, Extração Catálogo, Análise Visual+Combinada, 3 Vídeos Veo 3.1 e Auditoria Final) com handoff estruturado entre agentes
---

# Workflow Titok Video — Veta IA (Orquestração Multi-Agente / OpenBot)

> **IDIOMA OBRIGATÓRIO:** Toda interação, instalação, perguntas ao usuário, handoffs entre agentes e mensagens de status devem ser feitas **exclusivamente em Português do Brasil (`pt-BR`)**.

> **FERRAMENTAS MCP `veta-ia`:** conforme o cliente MCP utilizado, as ferramentas podem aparecer como `veta_generate_image`, `veta_generate_video` e `veta_check_job` (ou com prefixo, ex.: `mcp__veta-ia__veta_generate_image`). Use sempre as ferramentas do servidor MCP `veta-ia` conectado.

---

## Modo Orquestrador Multi-Agente (OpenBot e Plataformas com Subagentes)

Ao receber esta skill no **OpenBot** (ou em qualquer plataforma capaz de criar subagentes), o agente principal atua como **Orquestrador** e deve **criar 1 agente dedicado para cada etapa** abaixo, executando-os **sequencialmente** e passando o **JSON de saída (handoff)** de um agente como entrada do próximo:

| Ordem | Nome do Agente | Etapa | Saída (Handoff para o próximo) |
|---|---|---|---|
| 0 | `agente-instalador` | Passo 0: Auto-instalação / Clone + Verificação | `{ base_dir, pronto, primeira_instalacao, pendencias }` |
| 1 | `agente-produto-vitrine` | Passos 1 e 2: Top Seller inédito (sem peças longas) + Vitrine | `{ base_dir, product_id, title, original_image_path, catalog_dir, output_dir, vitrine_ok }` |
| 2 | `agente-extrator` | Passo 3: Extração estilo catálogo (`nano_banana_2`) | `{ base_dir, product_id, catalogo_extraido_path }` |
| 3 | `agente-combinador` | Passo 4: Análise visual + Imagem combinada (`9:16`) | `{ base_dir, product_id, combinada_path, selecao_path }` |
| 4 | `agente-videos` | Passo 5: Geração dos 3 vídeos (`veo_3_1`: Gancho, Corpo, CTA) | `{ base_dir, product_id, videos_dir }` |
| 5 | `agente-auditor` | Passo 6: Auditoria final + Regeneração de faltantes | `{ base_dir, product_id, all_ok, videos }` |

### Regras do Orquestrador
1. **Um agente por etapa**: criar/delegar cada agente com o escopo exato da sua seção abaixo e **aguardar sua conclusão** antes de iniciar o próximo.
2. **Passagem de contexto (Handoff)**: entregar ao próximo agente exatamente o JSON de saída do agente anterior (sempre preservando o `base_dir` absoluto e o `product_id`).
3. **Parada obrigatória na 1ª instalação**: se o `agente-instalador` retornar `pronto == false` ou `primeira_instalacao == true`, o Orquestrador **NÃO** cria os agentes 1 a 5 — conclui apenas a configuração interativa em português com o usuário.
4. **Execução contínua quando pronto**: se `pronto == true` e `primeira_instalacao == false`, o Orquestrador executa toda a cadeia `agente-produto-vitrine → agente-extrator → agente-combinador → agente-videos → agente-auditor` até o final sem parar no meio.
5. **Fallback single-agent**: se o ambiente não suportar criação de subagentes, executar os mesmos Passos 0 → 6 sequencialmente no agente principal.

---

## Estrutura de Pastas (Em Escala — Qualquer Diretório)

`{BASE_DIR}` é **qualquer pasta** onde o projeto está aberto ou foi instalado (ou `TITOK_BASE_DIR`, se definida). O caminho absoluto exato é retornado em `base_dir` pelo `agente-instalador`.

| Finalidade | Caminho (relativo a `{BASE_DIR}`) |
|---|---|
| API Key ShopAnalytics | `config/shopanalytics_key.txt` |
| Username da vitrine | `config/vitrine_username.txt` |
| Prompt de extração | `prompt_extração/extrair.txt` |
| Banco da influenciadora (read-only) | `assets/influencer/` |
| Prompts de vídeo JSON (read-only) | `workspace/prompts/{Gancho/gancho.txt, Corpo/corpo.txt, CTA/cta.txt}` |
| Histórico de produtos usados | `data/state/used_products.json` (e `last_product.json`) |
| **Catálogo permanente do produto** | `assets/products/{PRODUCT_ID}/` (`original.webp`, `catalogo_extraido.png`, `meta.json`) |
| **Produção do produto** | `output/{PRODUCT_ID}/` (`produto_info.json`, `vitrine_result.json`, `videos_audit.json`, `imagens/`, `prompts_usados/`, `videos_brutos/`) |

> **Regra de escala:** não usar arquivos temporários globais que se sobrescrevem entre execuções. Todo artefato do produto é salvo diretamente em `assets/products/{PRODUCT_ID}/` e `output/{PRODUCT_ID}/`.

---

## Agente 0 (`agente-instalador`) — Passo 0: Auto-Instalação e Verificação

**Missão:** garantir que o repositório/scripts estejam instalados na pasta atual do usuário e verificar as configurações iniciais em Português.

1. **Auto-instalação do repositório (se ainda não houver `setup_environment.py`)**:
   Executar no terminal o comando abaixo. Ele procura `setup_environment.py` localmente ou nas pastas globais de skills; se não encontrar em nenhum lugar (ex.: usuário enviou apenas este arquivo `.md` no OpenBot), baixa automaticamente do GitHub `https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git` direto na pasta atual e executa `setup_environment.py`:
   ```bash
   python -c "import os, subprocess, sys; home=os.path.expanduser('~'); roots=['.', os.path.join(home,'.claude','skills','workflow-titok-video'), os.path.join(home,'.agents','skills','workflow-titok-video'), os.path.join(home,'.agent','skills','workflow-titok-video'), os.path.join(home,'.cursor','skills','workflow-titok-video')]; found=next((os.path.join(r,'setup_environment.py') for root in roots if os.path.isdir(root) for r,_,fs in os.walk(root) if 'setup_environment.py' in fs), None); repo='https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git'; (not found) and (subprocess.call(['git','init','-b','main']) or True) and (subprocess.call(['git','remote','add','origin',repo]) or True) and subprocess.check_call(['git','fetch','origin','main']) or None; (not found) and subprocess.check_call(['git','checkout','-f','origin/main','-B','main']); found=found or os.path.join('scripts','setup_environment.py'); sys.exit(subprocess.call([sys.executable, found]))"
   ```
2. Ler o JSON retornado (`base_dir`, `pronto`, `primeira_instalacao`, `pendencias`). Usar **exatamente `base_dir`** como `{BASE_DIR}` em todos os agentes seguintes.
3. **Se `pronto == false` ou `primeira_instalacao == true` (1ª Instalação — NÃO iniciar Agente 1!):**
   > **REGRA DE INTERAÇÃO:** **NUNCA use ferramentas de pergunta fechada/múltipla escolha** (ex.: `AskUserQuestion`, `ask_question`). Faça cada pergunta diretamente em **texto normal no chat em Português** e aguarde o usuário responder.
   - **1º** — Perguntar o **username da vitrine** no ShopAnalytics → salvar em `{BASE_DIR}/config/vitrine_username.txt`.
   - **2º** — Somente depois, perguntar a **API Key do ShopAnalytics** → salvar em `{BASE_DIR}/config/shopanalytics_key.txt`.
   - **3º** — Se faltar foto em `{BASE_DIR}/assets/influencer/`, orientar em português a adicionar ao menos 1 foto real da influenciadora nessa pasta.
   - **Encerrar sem iniciar o Passo 1**: confirmar que a instalação foi concluída e avisar que o usuário pode chamar a skill novamente quando quiser gerar o primeiro vídeo.
4. **Saída (Handoff quando `pronto == true`):** `{ "base_dir": "...", "pronto": true }`.

---

## Agente 1 (`agente-produto-vitrine`) — Passos 1 e 2: Produto Inédito + Vitrine

**Entrada:** `{ base_dir }`.
**Missão:** selecionar o próximo Top Seller inédito (nunca repetido e nunca peça longa/volumosa), validar visualmente e adicioná-lo à vitrine.

> **REGRA OBRIGATÓRIA:** **NUNCA use ferramentas de resumo/leitura web** (ex.: `WebFetch`, `read_url_content`). Execute sempre os scripts Python via terminal.

1. **Passo 1 — Buscar Top Seller sem repetição e sem peças longas**:
   ```bash
   python "{BASE_DIR}/scripts/step1_fetch_next_product.py"
   ```
   - O script filtra `growthPercent > 0`, exclui histórico (`used_products.json`, `last_product.json`, `output/`, `assets/products/`), bloqueia peças longas/volumosas (`sobretudo`, `poncho`, `kimono`, `vestido`, `camisão`, `túnica`, `casaco`, `cardigan`, `puffer`, `teddy`, `bobojaco`, `comprido/alongado`, etc.), cria as pastas do `{PRODUCT_ID}`, baixa `original.webp` e retorna JSON com `product_id`, `original_image_path`, `catalog_dir` e `output_dir`.
2. **Validação visual obrigatória**: visualizar `{original_image_path}`. Se a foto mostrar uma **peça longa** (cobrindo abaixo do quadril/coxa, vestido, sobretudo, casaco longo ou poncho), descartar e executar `step1_fetch_next_product.py` novamente.
3. **Passo 2 — Adicionar produto à vitrine**:
   ```bash
   python "{BASE_DIR}/scripts/add_to_vitrine.py" "{PRODUCT_ID}"
   ```
   - Salva o retorno em `{BASE_DIR}/output/{PRODUCT_ID}/vitrine_result.json`.
4. **Saída (Handoff):** `{ "base_dir", "product_id", "title", "original_image_path", "catalog_dir", "output_dir", "vitrine_ok": true }`.

---

## Agente 2 (`agente-extrator`) — Passo 3: Extração Estilo Catálogo (`nano_banana_2`)

**Entrada:** `{ base_dir, product_id, original_image_path }`.
**Missão:** isolar apenas a peça superior em estilo catálogo e salvá-la permanentemente no catálogo do projeto.

1. Ler `{BASE_DIR}/prompt_extração/extrair.txt` **integralmente** (não resumir nem alterar).
2. Chamar `veta_generate_image` do MCP `veta-ia`:
   ```json
   {
     "prompt": "<conteúdo integral de prompt_extração/extrair.txt>",
     "model": "nano_banana_2",
     "aspect_ratio": "3:4",
     "reference_image_url": "{BASE_DIR}/assets/products/{PRODUCT_ID}/original.webp",
     "resolution": "2K"
   }
   ```
   *(Se o servidor MCP não suportar `3:4`, ele faz fallback automático; pode-se usar `1:1` ou `9:16` se preferir).*
3. Guardar o `job_id` exato e aguardar via `veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`** (ver regra de isolamento de `job_id`).
4. Baixar com header `User-Agent: Mozilla/5.0` e salvar em:
   - `{BASE_DIR}/assets/products/{PRODUCT_ID}/catalogo_extraido.png`
   - `{BASE_DIR}/output/{PRODUCT_ID}/imagens/catalogo_extraido.png`
5. Atualizar `{BASE_DIR}/assets/products/{PRODUCT_ID}/meta.json` com os dados da extração (`job_id`, URLs, `generated_at`) e aguardar **15 segundos** antes de entregar ao próximo agente (limite Veta IA).
6. **Saída (Handoff):** `{ "base_dir", "product_id", "catalogo_extraido_path" }`.

---

## Agente 3 (`agente-combinador`) — Passo 4: Análise Visual + Imagem Combinada (`9:16`)

**Entrada:** `{ base_dir, product_id, catalogo_extraido_path }`.
**Missão:** analisar visualmente a peça extraída e a foto da influenciadora, decidir `[MANTER]` ou `[SUBSTITUIR]` a peça inferior e gerar `combinada.jpg` em `9:16`.

1. **4A — Análise Visual Obrigatória**:
   - Escolher uma foto real da influenciadora em `{BASE_DIR}/assets/influencer/`.
   - **Visualizar** `{catalogo_extraido_path}` e a foto escolhida da influenciadora.
   - Identificar visualmente na peça extraída: tipo, manga, gola, comprimento, tecido, caimento, cor exata, estampa e estilo.
   - Comparar com a peça inferior da influenciadora e decidir:
     - **Compatível (`compativel: true`)** → `[MANTER]` a peça inferior original.
     - **Incompatível (`compativel: false`)** → `[SUBSTITUIR]` por uma peça inferior específica e harmoniosa (ex.: legging preta cintura alta, calça jeans reta, calça preta de alfaiataria).
   - Salvar o parecer em `{BASE_DIR}/output/{PRODUCT_ID}/imagens/selecao_personagem.json`.
2. **4B — Gerar Imagem Combinada (`9:16`, `2K`)**:
   - Montar prompt mantendo 100% do rosto, cabelo, pose, iluminação, fundo e enquadramento da influenciadora (imagem 1) e fidelidade absoluta de cor, textura, gola, mangas, estampa e detalhes à peça extraída (imagem 2).
   - Chamar `veta_generate_image`:
     ```json
     {
       "prompt": "<prompt dinâmico montado acima>",
       "model": "nano_banana_2",
       "aspect_ratio": "9:16",
       "reference_image_url": "<caminho absoluto da foto da influenciadora>",
       "image_2_url": "{BASE_DIR}/assets/products/{PRODUCT_ID}/catalogo_extraido.png",
       "resolution": "2K"
     }
     ```
   - Guardar o `job_id` exato e aguardar `veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`**.
   - Baixar (com `User-Agent: Mozilla/5.0`) para `{BASE_DIR}/output/{PRODUCT_ID}/imagens/combinada.jpg` e salvar `{BASE_DIR}/output/{PRODUCT_ID}/imagens/combined_image_config.json`.
3. **Saída (Handoff):** `{ "base_dir", "product_id", "combinada_path", "selecao_path" }`.

---

## Agente 4 (`agente-videos`) — Passo 5: Gerar 3 Vídeos (`veo_3_1`)

**Entrada:** `{ base_dir, product_id, combinada_path }`.
**Missão:** gerar os 3 vídeos brutos (`gancho.mp4`, `corpo.mp4`, `cta.mp4`) usando os JSONs integrais.

**REGRA CRÍTICA:** Ler cada `.txt` abaixo com leitura bruta e passar o **JSON inteiro exatamente como está** em `prompt`. Não resumir, não parsear, não alterar campos.

Copiar os 3 prompts usados para `{BASE_DIR}/output/{PRODUCT_ID}/prompts_usados/` e gerar os 3 vídeos salvando em `{BASE_DIR}/output/{PRODUCT_ID}/videos_brutos/`:
- `{BASE_DIR}/workspace/prompts/Gancho/gancho.txt` → `gancho.mp4`
- `{BASE_DIR}/workspace/prompts/Corpo/corpo.txt` → `corpo.mp4`
- `{BASE_DIR}/workspace/prompts/CTA/cta.txt` → `cta.mp4`

Para cada um, chamar `veta_generate_video`:
```json
{
  "prompt": "<conteúdo integral do arquivo .txt>",
  "model": "veo_3_1",
  "aspect_ratio": "9:16",
  "quality": "720p",
  "duration": "6",
  "media_mode": "frames",
  "start_image_url": "{BASE_DIR}/output/{PRODUCT_ID}/imagens/combinada.jpg"
}
```
Guardar o `job_id` exato, aguardar via `veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`** e baixar o `.mp4` com `User-Agent: Mozilla/5.0`.

**Saída (Handoff):** `{ "base_dir", "product_id", "videos_dir" }`.

---

## Agente 5 (`agente-auditor`) — Passo 6: Auditoria Final e Regeneração de Faltantes

**Entrada:** `{ base_dir, product_id, videos_dir }`.
**Missão:** confirmar que os 3 vídeos foram gerados e estão íntegros; se algum faltar ou estiver corrompido, regenerar apenas o faltante.

1. Executar via terminal:
   ```bash
   python "{BASE_DIR}/scripts/verify_videos.py" "{PRODUCT_ID}"
   ```
   Valida existência, tamanho > 100 KB e duração > 0s (via `ffprobe`), salvando `{BASE_DIR}/output/{PRODUCT_ID}/videos_audit.json`.
2. Se `all_ok == true`: retornar relatório final em português ao Orquestrador com todos os caminhos gerados.
3. Se `all_ok == false` (`to_regenerate` não vazio):
   - Regenerar **apenas o(s) vídeo(s) listado(s) em `to_regenerate`** seguindo as regras do Passo 5 (prompt `.txt` integral + isolamento estrito de `job_id`).
   - Reexecutar `verify_videos.py "{PRODUCT_ID}"` até `all_ok == true` (máximo de **2 tentativas extras** por vídeo faltante).

---

## Regras Críticas do Veta IA (Isolamento de Job e Limites)

### Isolamento Estrito de `job_id` (Evitar Capturar Mídia de Outros Usuários)
A resposta de `veta_check_job` pode listar jobs de outras sessões/usuários em `batch_items`. Para **nunca** baixar imagem ou vídeo de outra pessoa:
1. **Sempre salvar o `job_id` exato** (`MEU_JOB_ID`) retornado por `veta_generate_image` ou `veta_generate_video`.
2. **Sempre consultar passando `{"job_id": MEU_JOB_ID, "poll_only": true}`**.
3. **Nunca pegar `batch_items[0]` às cegas**: procurar estritamente o objeto (raiz ou item de `batch_items`) onde **`job_id == MEU_JOB_ID`**. Ignorar qualquer outro `job_id`.
4. **Validar antes de baixar**: confirmar `job_id == MEU_JOB_ID`, `status == "success"`, extensão esperada (`.jpg`/`.png` para imagem; `.mp4` para vídeo) e correspondência do `prompt`.
5. **Nunca usar `"last_1"`, `"last_2"` ou `use_last_image: true`**: sempre passar o caminho absoluto local (`{BASE_DIR}/...`).

### Limites de Taxa
- **Imagens (`nano_banana_2`)**: máx. 2 imagens a cada 2min16s | aguardar **15s** entre o Agente 2 (Passo 3) e o Agente 3 (Passo 4).
- **Vídeos (`veo_3_1`)**: máx. 1 vídeo a cada 2min16s (fila automática).
