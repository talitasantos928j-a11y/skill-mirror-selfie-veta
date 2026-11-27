---
name: workflow-titok-video
description: Workflow em escala para criar vídeos de moda 9:16 no TikTok usando ShopAnalytics + Veta IA (auto-instalação via GitHub, busca sem repetição sem peças longas, adição à vitrine, catálogo de peças extraídas em assets/products/{PRODUCT_ID}, análise visual + imagem combinada 9:16, 3 vídeos Veo 3.1 e auditoria final)
---

# Workflow Titok Video - Veta IA

Pipeline preparado para **execução em escala** (sem sobrescrita entre produtos): cada produto já nasce isolado em `assets/products/{PRODUCT_ID}/` (catálogo permanente) e `output/{PRODUCT_ID}/` (produção completa).

## Estrutura de Pastas (Em Escala)

Repositório oficial: `https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git`
`{BASE_DIR}` = pasta local do projeto (detectada automaticamente pelos scripts; ex.: pasta atual do workspace ou `~/skill-mirror-selfie-veta`).

| Finalidade | Caminho (relativo a `{BASE_DIR}`) |
|---|---|
| API Key ShopAnalytics | `config/shopanalytics_key.txt` |
| Username da vitrine | `config/vitrine_username.txt` |
| Prompt de extração | `prompt_extração/extrair.txt` |
| Banco da influenciadora (read-only) | `assets/influencer/` |
| Prompts de vídeo JSON (read-only) | `workspace/prompts/{Gancho/gancho.txt, Corpo/corpo.txt, CTA/cta.txt}` |
| Histórico de produtos usados | `data/state/used_products.json` (e `last_product.json`) |
| **Catálogo permanente do produto** | `assets/products/{PRODUCT_ID}/` (`original.webp`, `catalogo_extraido.png`, `meta.json`) |
| **Produção do produto** | `output/{PRODUCT_ID}/` (`produto_info.json`, `vitrine_result.json`, `imagens/`, `prompts_usados/`, `videos_brutos/`, `videos_audit.json`) |

> **Regra de escala:** não usar arquivos temporários globais que se sobrescrevem entre execuções. Todo artefato do produto é salvo diretamente em `assets/products/{PRODUCT_ID}/` e `output/{PRODUCT_ID}/`.

---

## Passo 0: Auto-Instalação e Verificação do Ambiente

Antes de iniciar o Passo 1, garantir que o projeto esteja instalado e configurado:

1. **Se os scripts do projeto ainda não existirem no diretório atual**: clonar o repositório oficial automaticamente via terminal:
   ```bash
   git clone https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git
   ```
   E usar a pasta clonada como `{BASE_DIR}`.
2. Executar o script de verificação/auto-instalação:
   ```bash
   python "{BASE_DIR}/scripts/setup_environment.py"
   ```
   O script cria automaticamente todas as pastas ausentes, inicializa `data/state/used_products.json`, garante `prompt_extração/extrair.txt` e instala `requests` se necessário.
3. **Configuração manual na primeira instalação (SEMPRE em português do Brasil)**:
   - **REGRAS CRÍTICAS:**
     - **Comunique-se sempre em português do Brasil (pt-BR)** em todas as perguntas e avisos da instalação.
     - **NUNCA use a ferramenta `AskUserQuestion`** para pedir username ou API Key (ela só aceita múltipla escolha e gera `Invalid tool parameters`). Envie sempre uma mensagem em texto normal e pare o turno aguardando a resposta.
   - **Ordem obrigatória das perguntas (uma de cada vez):**
     1. **Primeiro (`needs_username == true`)**: perguntar em português do Brasil: *"Qual é o seu username da vitrine no ShopAnalytics?"* e aguardar a resposta. Ao receber, salvar com:
        ```bash
        python "{BASE_DIR}/scripts/setup_environment.py" --username "<USERNAME>"
        ```
     2. **Depois (`needs_api_key == true`)**: perguntar em português do Brasil: *"Agora, informe a sua API Key do ShopAnalytics:"* e aguardar a resposta. Ao receber, salvar com:
        ```bash
        python "{BASE_DIR}/scripts/setup_environment.py" --api-key "<CHAVE>"
        ```
     3. Se `assets/influencer/` ainda estiver vazio, avisar em português do Brasil para o usuário adicionar as fotos da influenciadora em `{BASE_DIR}/assets/influencer/`.
4. Quando `ready: true`, seguir direto para o Passo 1.

---

## Passo 1: Buscar Top Seller sem Repetição (ShopAnalytics)

> **REGRA OBRIGATÓRIA:** **NUNCA use `WebFetch`** para consultar a API ShopAnalytics (o `WebFetch` resume a resposta em texto simples e remove `id`, `img`, `url` e `growthPercent`). Execute sempre via terminal (Bash/Python) para ler o JSON bruto.

1. Executar via terminal o script oficial do Passo 1:
   ```bash
   python "{BASE_DIR}/scripts/step1_fetch_next_product.py"
   ```
   O script já faz automaticamente:
   - Lê `config/shopanalytics_key.txt` e consulta o JSON bruto de `https://ia.shopanalytics.shop/api/top-sellers` (`30d`, parte superior feminina, `50-100`, `1000+`, `limit=50`).
   - Carrega o histórico anti-repetição (`data/state/used_products.json`, `last_product.json`, `output/` e `assets/products/`), filtra `growthPercent > 0`, ordena decrescente e exclui qualquer `id`/`url` já utilizado.
   - **Nunca seleciona peças longas/alongadas ou casacos volumosos** (`sobretudo`, `poncho`, `kimono`, `vestido`, `camisão`, `túnica`, `casaco`, `cardigan`, `puffer`, `teddy`, `bobojaco`, `comprido/alongado`, etc.), priorizando peças superiores curtas/padrão com alta fidelidade na imagem combinada.
   - Registra imediatamente o produto inédito (`PRODUCT_ID`) no histórico permanente.
   - Cria `assets/products/{PRODUCT_ID}/` e `output/{PRODUCT_ID}/{imagens, prompts_usados, videos_brutos}/`.
   - Baixa `original.webp` e salva `meta.json` + `produto_info.json`, retornando no stdout um JSON com `product_id`, `original_image_path`, `catalog_dir` e `output_dir`.
2. **Validação visual rápida (obrigatória antes do Passo 2)**: visualizar `original.webp`. Se a foto mostrar uma **peça longa** (cobrindo abaixo do quadril/coxa, vestido, sobretudo, casaco/cardigan longo ou poncho) que possa distorcer na imagem combinada, **descartar** e executar o Passo 1 novamente para pegar o próximo produto inédito com caimento fiel.

---

## Passo 2: Adicionar Produto à Vitrine (ShopAnalytics)

Logo após a escolha do produto no Passo 1, adicionar o `{PRODUCT_ID}` escolhido à vitrine do usuário:

> **REGRA OBRIGATÓRIA:** **NUNCA use `WebFetch`**. Execute via terminal para disparar a ação real na API.

1. Executar via terminal passando o `{PRODUCT_ID}` retornado no Passo 1:
   ```bash
   python "{BASE_DIR}/scripts/add_to_vitrine.py" "{PRODUCT_ID}"
   ```
   O script lê `config/shopanalytics_key.txt` e `config/vitrine_username.txt`, chama `GET https://ia.shopanalytics.shop/api/top-sellers?vitrine_action=add&product_id={PRODUCT_ID}&username={USERNAME}&api_key={API_KEY}` e salva o retorno em `output/{PRODUCT_ID}/vitrine_result.json`.

---

## Passo 3: Extrair Peça em Estilo Catálogo (`nano_banana_2`)

Antes de vestir a influenciadora, extrair apenas a peça superior e salvá-la permanentemente no catálogo do projeto:

1. Ler `{BASE_DIR}/prompt_extração/extrair.txt` **integralmente** (não resumir nem alterar).
2. Chamar `mcp__veta-ia__veta_generate_image`:
   ```json
   {
     "prompt": "<conteúdo integral de prompt_extração/extrair.txt>",
     "model": "nano_banana_2",
     "aspect_ratio": "3:4",
     "reference_image_url": "{BASE_DIR}/assets/products/{PRODUCT_ID}/original.webp",
     "resolution": "2K"
   }
   ```
   *(Nota: se o servidor MCP não suportar `3:4`, ele faz fallback automático; pode-se usar `1:1` ou `9:16` se preferir proporção fixa).*
3. Guardar o `job_id` exato retornado e aguardar via `mcp__veta-ia__veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`** (ver regra de isolamento abaixo — nunca usar `batch_items[0]` às cegas).
4. Baixar usando header `User-Agent: Mozilla/5.0` (evita `403 Forbidden`) e salvar em:
   - `assets/products/{PRODUCT_ID}/catalogo_extraido.png` (catálogo permanente reutilizável)
   - `output/{PRODUCT_ID}/imagens/catalogo_extraido.png` (cópia da produção)
5. Atualizar `assets/products/{PRODUCT_ID}/meta.json` com os dados da extração (`job_id`, URLs, `generated_at`).
6. Respeitar o intervalo de **15 segundos** antes da próxima chamada de `veta_generate_image`.

---

## Passo 4: Análise Visual + Imagem Combinada (`nano_banana_2` — `9:16`)

### 4A. Análise Visual Obrigatória (antes de gerar)
1. Escolher uma foto da influenciadora em `{BASE_DIR}/assets/influencer/`.
2. **Visualizar** `{BASE_DIR}/assets/products/{PRODUCT_ID}/catalogo_extraido.png` e a foto escolhida da influenciadora.
3. Identificar visualmente na peça extraída: tipo, manga, gola, comprimento (padrão/cropped/alongada), tecido, caimento, cor exata, estampa e estilo (fitness, casual, social, etc.).
4. Comparar com a peça inferior visível na foto da influenciadora e decidir:
   - **Compatível (`compativel: true`)**: estilo, proporção e cor harmonizam → `[MANTER]` a peça inferior original.
   - **Incompatível (`compativel: false`)**: conflito de estilo, cor ou proporção → `[SUBSTITUIR]` por uma peça inferior específica e harmoniosa (ex.: legging preta cintura alta, calça jeans reta, calça de alfaiataria preta, etc.).
5. Salvar a seleção e o parecer visual em `output/{PRODUCT_ID}/imagens/selecao_personagem.json`.

### 4B. Gerar Imagem Combinada
1. Montar o prompt usando a descrição fiel observada visualmente, aplicando:
   - **Cenário da influenciadora (imagem 1)**: manter exatamente a mesma pose, rosto, cabelo, expressão facial, iluminação, fundo, ângulo de câmera e estilo fotorealista. Aplicar `[MANTER]` ou `[SUBSTITUIR]` na peça inferior conforme a análise visual.
   - **Fidelidade absoluta à peça extraída (imagem 2)**: manter cor exata (sem alterar matiz/saturação), textura, caimento, gola, mangas, estampa e acabamentos idênticos à referência; não inventar nem alterar detalhes.
2. Chamar `mcp__veta-ia__veta_generate_image` passando **`catalogo_extraido.png`** em `image_2_url`:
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
3. Guardar o `job_id` exato retornado e aguardar `mcp__veta-ia__veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`**.
4. Baixar (com `User-Agent: Mozilla/5.0`) para `output/{PRODUCT_ID}/imagens/combinada.jpg` e salvar rastreabilidade em `output/{PRODUCT_ID}/imagens/combined_image_config.json`.

---

## Passo 5: Gerar 3 Vídeos — Gancho, Corpo e CTA (`veo_3_1`)

**REGRA CRÍTICA:** Ler cada arquivo `.txt` abaixo com leitura bruta e passar o **JSON inteiro exatamente como está** em `prompt`. Não resumir, não parsear, não alterar campos.

Copiar os 3 prompts usados para `output/{PRODUCT_ID}/prompts_usados/` e gerar os 3 vídeos salvando direto em `output/{PRODUCT_ID}/videos_brutos/`:
- `workspace/prompts/Gancho/gancho.txt` → `output/{PRODUCT_ID}/videos_brutos/gancho.mp4`
- `workspace/prompts/Corpo/corpo.txt` → `output/{PRODUCT_ID}/videos_brutos/corpo.mp4`
- `workspace/prompts/CTA/cta.txt` → `output/{PRODUCT_ID}/videos_brutos/cta.mp4`

Chamar `mcp__veta-ia__veta_generate_video`:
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
Para cada vídeo, guardar o `job_id` exato retornado, aguardar via `mcp__veta-ia__veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`**, e só então baixar o `.mp4` correspondente (com `User-Agent: Mozilla/5.0`).

---

## Passo 6: Auditoria Final dos Vídeos e Regeneração de Faltantes

Após finalizar o Passo 5, **sempre conferir** se todos os 3 vídeos (`gancho.mp4`, `corpo.mp4`, `cta.mp4`) foram realmente gerados e estão íntegros:

1. Executar via terminal:
   ```bash
   python "{BASE_DIR}/scripts/verify_videos.py" "{PRODUCT_ID}"
   ```
   O script valida se `gancho.mp4`, `corpo.mp4` e `cta.mp4` existem em `output/{PRODUCT_ID}/videos_brutos/`, têm tamanho > 100 KB e duração > 0s (via `ffprobe`, se instalado), salvando o relatório em `output/{PRODUCT_ID}/videos_audit.json`.
2. Se `all_ok == true`: encerrar e reportar sucesso ao usuário com os caminhos dos arquivos.
3. Se `all_ok == false` (`to_regenerate` não vazio):
   - Gerar **apenas o(s) vídeo(s) listado(s) em `to_regenerate`** repetindo o Passo 5 para o(s) trecho(s) faltante(s)/inválido(s) (usando `output/{PRODUCT_ID}/imagens/combinada.jpg`, o prompt `.txt` integral correspondente e a regra estrita de isolamento de `job_id`).
   - Reexecutar `verify_videos.py "{PRODUCT_ID}"` após baixar, até `all_ok == true` (máximo de **2 tentativas extras** por vídeo faltante; se persistir falha no servidor, reportar qual vídeo falhou).

---

## Regras Críticas do Veta IA (Isolamento de Job e Limites)

### Isolamento Estrito de `job_id` (Evitar Capturar Mídia de Outros Usuários)
A resposta de `veta_check_job` pode listar jobs de outras sessões/usuários dentro de `batch_items`. Para **nunca** baixar imagem ou vídeo de outra pessoa:
1. **Sempre salvar o `job_id` exato** (`MEU_JOB_ID`) retornado por `veta_generate_image` ou `veta_generate_video`.
2. **Sempre consultar passando `{"job_id": MEU_JOB_ID, "poll_only": true}`** (evita o retorno misturado de outros jobs da fila).
3. **Nunca pegar `batch_items[0]` às cegas**: procurar estritamente o objeto (raiz ou item de `batch_items`) onde **`job_id == MEU_JOB_ID`**. Se o retorno trouxer outro `job_id`, **ignorar completamente** e continuar aguardando o `MEU_JOB_ID`.
4. **Validar antes de baixar**: confirmar que `job_id == MEU_JOB_ID`, `status == "success"`, a extensão da URL corresponde ao tipo esperado (imagem `.jpg`/`.png` nos Passos 3–4; vídeo `.mp4` no Passo 5) e o `prompt` do item corresponde ao que foi enviado.
5. **Nunca usar `"last_1"`, `"last_2"` ou `use_last_image: true`**: sempre passar o caminho absoluto local (`{BASE_DIR}/...`) nas chamadas de imagem e vídeo.

### Limites de Taxa
- **Imagens (`nano_banana_2`)**: máx. 2 imagens a cada 2min16s | aguardar **15s** entre a 1ª (Passo 3) e a 2ª (Passo 4).
- **Vídeos (`veo_3_1`)**: máx. 1 vídeo a cada 2min16s (fila automática).
