---
name: workflow-titok-video
description: Workflow universal plug-and-play em escala para criar vídeos de moda 9:16 no TikTok usando ShopAnalytics + MCP Veta IA (auto-instalação em português, busca sem repetição/sem peças longas, adição à vitrine, catálogo de peças extraídas, análise visual + imagem combinada 9:16, 3 vídeos Veo 3.1 e auditoria final)
---

# Workflow Titok Video - Veta IA

> **IDIOMA OBRIGATÓRIO:** Toda interação, instalação, perguntas ao usuário e mensagens de status devem ser feitas **exclusivamente em Português do Brasil (`pt-BR`)**.

Pipeline universal compatível com **qualquer agente com suporte a Skills + MCP** (Claude Desktop, Claude Code, Antigravity, Cursor, Codex, Gemini CLI, Windsurf, etc.), preparado para **execução em escala** e **auto-instalação em qualquer PC**: cada produto nasce isolado em `{BASE_DIR}/assets/products/{PRODUCT_ID}/` (catálogo permanente) e `{BASE_DIR}/output/{PRODUCT_ID}/` (produção completa).

> **Ferramentas do MCP `veta-ia`:** conforme o cliente MCP utilizado, as ferramentas podem aparecer como `veta_generate_image`, `veta_generate_video` e `veta_check_job` (ou com prefixo de servidor, ex.: `mcp__veta-ia__veta_generate_image`). Use sempre as ferramentas correspondentes do servidor MCP `veta-ia` conectado.

## Estrutura de Pastas (Em Escala — Qualquer Diretório)

`{BASE_DIR}` é **qualquer pasta** onde o repositório foi clonado ou a pasta atualmente aberta no editor/terminal (ou `TITOK_BASE_DIR`, se definida). O caminho absoluto exato é retornado no campo `base_dir` pelo Passo 0.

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

## Passo 0: Auto-Instalação e Verificação do Ambiente (Em Português)

Antes de qualquer coisa, executar o comando abaixo no terminal — ele localiza automaticamente `setup_environment.py` (na pasta atual, em subpasta clonada ou nas pastas globais de skills `~/.claude/skills/`, `~/.agents/skills/`, `~/.agent/skills/`, `~/.cursor/skills/`) e instala/verifica tudo **dentro da pasta atual do usuário**:

```bash
python -c "import os, subprocess, sys; home=os.path.expanduser('~'); roots=['.', os.path.join(home,'.claude','skills','workflow-titok-video'), os.path.join(home,'.agents','skills','workflow-titok-video'), os.path.join(home,'.agent','skills','workflow-titok-video'), os.path.join(home,'.cursor','skills','workflow-titok-video')]; found=next((os.path.join(r,'setup_environment.py') for root in roots if os.path.isdir(root) for r,_,fs in os.walk(root) if 'setup_environment.py' in fs), None); sys.exit('setup_environment.py nao encontrado') if not found else sys.exit(subprocess.call([sys.executable, found]))"
```

O script retorna um JSON com o caminho absoluto exato em **`base_dir`**. **REGRA CRÍTICA:** usar **exatamente o valor de `base_dir`** retornado por esse JSON como `{BASE_DIR}` em TODOS os passos seguintes (nunca inventar, fixar `Titok` ou adivinhar caminhos).

### Fluxo Obrigatório na 1ª Instalação (NÃO iniciar o Passo 1!)
Se `pronto == false` ou `primeira_instalacao == true`, realizar **APENAS a instalação e configuração**, **SEM executar o Passo 1**, seguindo exatamente esta ordem em **Português do Brasil**:

> **REGRA DE INTERAÇÃO:** **NUNCA use ferramentas de pergunta fechada/múltipla escolha** (ex.: `AskUserQuestion`, `ask_question`), pois username, API Key e fotos são respostas abertas. Faça cada pergunta diretamente em **texto normal na resposta do chat** e encerre o turno aguardando o usuário responder.

1. **1º — Solicitar o `username` da vitrine** (se pendente):
   - Perguntar ao usuário em texto normal no chat (em português) qual é o **username da vitrine** dele no ShopAnalytics e encerrar o turno aguardando a resposta.
   - Assim que ele responder, salvar o valor em `{BASE_DIR}/config/vitrine_username.txt`.
2. **2º — Depois solicitar a API Key do ShopAnalytics** (se pendente):
   - Somente **após** receber e salvar o username da vitrine, perguntar em texto normal no chat (em português) pela **API Key do ShopAnalytics** e encerrar o turno aguardando a resposta.
   - Assim que ele responder, salvar a chave em `{BASE_DIR}/config/shopanalytics_key.txt`.
3. **3º — Fotos da influenciadora** (se pendente):
   - Informar em texto normal no chat (em português) o caminho `{BASE_DIR}/assets/influencer/` e orientar o usuário a adicionar ao menos 1 foto da influenciadora nessa pasta.
4. **Encerrar apenas com a instalação concluída**:
   - **NÃO iniciar o Passo 1 automaticamente** durante a instalação!
   - Confirmar em português que a instalação foi concluída com sucesso e avisar: *"Tudo instalado e configurado! Quando quiser gerar seu primeiro vídeo, basta executar a skill `workflow-titok-video` novamente."*

### Quando já estiver instalado (`pronto == true` e `primeira_instalacao == false`)
Executar **todos os Passos 1 → 2 → 3 → 4 → 5 → 6 em sequência completa** sem parar no meio (não parar após baixar `original.webp` ou ler prompts — concluir até a auditoria final dos 3 vídeos no Passo 6).

---

## Passo 1: Buscar Top Seller sem Repetição (ShopAnalytics)

> **REGRA OBRIGATÓRIA:** **NUNCA use ferramentas de resumo/leitura web** (ex.: `WebFetch`, `read_url_content`) para consultar a API ShopAnalytics, pois elas resumem a resposta em texto simples e removem `id`, `img`, `url` e `growthPercent`. Execute sempre via terminal (Python).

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

> **REGRA OBRIGATÓRIA:** **NUNCA use ferramentas de resumo web**. Execute via terminal para disparar a ação real na API.

1. Executar via terminal passando o `{PRODUCT_ID}` retornado no Passo 1:
   ```bash
   python "{BASE_DIR}/scripts/add_to_vitrine.py" "{PRODUCT_ID}"
   ```
   O script lê `config/shopanalytics_key.txt` e `config/vitrine_username.txt`, chama `GET https://ia.shopanalytics.shop/api/top-sellers?vitrine_action=add&product_id={PRODUCT_ID}&username={USERNAME}&api_key={API_KEY}` e salva o retorno em `output/{PRODUCT_ID}/vitrine_result.json`.

---

## Passo 3: Extrair Peça em Estilo Catálogo (`nano_banana_2`)

Antes de vestir a influenciadora, extrair apenas a peça superior e salvá-la permanentemente no catálogo do projeto:

1. Ler `{BASE_DIR}/prompt_extração/extrair.txt` **integralmente** (não resumir nem alterar).
2. Chamar a ferramenta `veta_generate_image` do MCP `veta-ia`:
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
3. Guardar o `job_id` exato retornado e aguardar via `veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`** (ver regra de isolamento abaixo — nunca usar `batch_items[0]` às cegas).
4. Baixar usando header `User-Agent: Mozilla/5.0` (evita `403 Forbidden`) e salvar em:
   - `{BASE_DIR}/assets/products/{PRODUCT_ID}/catalogo_extraido.png` (catálogo permanente reutilizável)
   - `{BASE_DIR}/output/{PRODUCT_ID}/imagens/catalogo_extraido.png` (cópia da produção)
5. Atualizar `{BASE_DIR}/assets/products/{PRODUCT_ID}/meta.json` com os dados da extração (`job_id`, URLs, `generated_at`).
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
5. Salvar a seleção e o parecer visual em `{BASE_DIR}/output/{PRODUCT_ID}/imagens/selecao_personagem.json`.

### 4B. Gerar Imagem Combinada
1. Montar o prompt usando a descrição fiel observada visualmente, aplicando:
   - **Cenário da influenciadora (imagem 1)**: manter exatamente a mesma pose, rosto, cabelo, expressão facial, iluminação, fundo, ângulo de câmera e estilo fotorealista. Aplicar `[MANTER]` ou `[SUBSTITUIR]` na peça inferior conforme a análise visual.
   - **Fidelidade absoluta à peça extraída (imagem 2)**: manter cor exata (sem alterar matiz/saturação), textura, caimento, gola, mangas, estampa e acabamentos idênticos à referência; não inventar nem alterar detalhes.
2. Chamar `veta_generate_image` passando **`catalogo_extraido.png`** em `image_2_url`:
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
3. Guardar o `job_id` exato retornado e aguardar `veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`**.
4. Baixar (com `User-Agent: Mozilla/5.0`) para `{BASE_DIR}/output/{PRODUCT_ID}/imagens/combinada.jpg` e salvar rastreabilidade em `{BASE_DIR}/output/{PRODUCT_ID}/imagens/combined_image_config.json`.

---

## Passo 5: Gerar 3 Vídeos — Gancho, Corpo e CTA (`veo_3_1`)

**REGRA CRÍTICA:** Ler cada arquivo `.txt` abaixo com leitura bruta e passar o **JSON inteiro exatamente como está** em `prompt`. Não resumir, não parsear, não alterar campos.

Copiar os 3 prompts usados para `{BASE_DIR}/output/{PRODUCT_ID}/prompts_usados/` e gerar os 3 vídeos salvando direto em `{BASE_DIR}/output/{PRODUCT_ID}/videos_brutos/`:
- `{BASE_DIR}/workspace/prompts/Gancho/gancho.txt` → `{BASE_DIR}/output/{PRODUCT_ID}/videos_brutos/gancho.mp4`
- `{BASE_DIR}/workspace/prompts/Corpo/corpo.txt` → `{BASE_DIR}/output/{PRODUCT_ID}/videos_brutos/corpo.mp4`
- `{BASE_DIR}/workspace/prompts/CTA/cta.txt` → `{BASE_DIR}/output/{PRODUCT_ID}/videos_brutos/cta.mp4`

Chamar `veta_generate_video`:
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
Para cada vídeo, guardar o `job_id` exato retornado, aguardar via `veta_check_job({"job_id": "<MEU_JOB_ID>", "poll_only": true})` **validando `item.job_id == MEU_JOB_ID` e `status == "success"`**, e só então baixar o `.mp4` correspondente (com `User-Agent: Mozilla/5.0`).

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
   - Gerar **apenas o(s) vídeo(s) listado(s) em `to_regenerate`** repetindo o Passo 5 para o(s) trecho(s) faltante(s)/inválido(s) (usando `{BASE_DIR}/output/{PRODUCT_ID}/imagens/combinada.jpg`, o prompt `.txt` integral correspondente e a regra estrita de isolamento de `job_id`).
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
