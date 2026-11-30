<p align="center">
  <img src="assets/veta-ia-logo.png" alt="Veta IA" width="220" />
</p>

# Workflow Titok Video — Veta IA (Agent Skill Universal)

Skill universal no padrão aberto **Agent Skills (`SKILL.md`)**, compatível com **Claude Desktop, Claude Code, Antigravity, Cursor, Codex CLI, Gemini CLI, Windsurf, OpenCode** e qualquer outro agente com suporte a Skills + MCP.

Funciona em **qualquer pasta** onde o repositório for clonado (não precisa se chamar `Titok`) — ou em `~/Titok` automaticamente quando instalado como plugin/skill global.

Automatiza em escala a criação de vídeos verticais (`9:16`) de moda para TikTok/Reels usando **ShopAnalytics + MCP Veta IA**.

## O que a skill faz

- **Passo 0 — Auto-instalação em Português**: cria automaticamente a estrutura em `~/Titok` (ou `TITOK_BASE_DIR`), copia scripts/prompts padrão, solicita 1º o username da vitrine e depois a API Key do ShopAnalytics (sem iniciar o Passo 1 na 1ª execução).
- **Passo 1 — Busca inteligente sem repetição**: consulta Top Sellers (JSON bruto), bloqueia peças longas/volumosas automaticamente + validação visual e garante que nenhum produto se repita (`data/state/used_products.json`).
- **Passo 2 — Vitrine**: adiciona o produto escolhido automaticamente à vitrine via API ShopAnalytics.
- **Passo 3 — Extração estilo catálogo**: isola a peça superior (`nano_banana_2`) e salva permanentemente em `assets/products/{PRODUCT_ID}/catalogo_extraido.png`.
- **Passo 4 — Análise visual + Imagem combinada (`9:16`)**: analisa visualmente a peça extraída e a foto da influenciadora, decide automaticamente `[MANTER]` ou `[SUBSTITUIR]` a peça inferior e gera `output/{PRODUCT_ID}/imagens/combinada.jpg`.
- **Passo 5 — 3 Vídeos (`veo_3_1`)**: gera `gancho.mp4`, `corpo.mp4` e `cta.mp4` com isolamento estrito de `job_id` (nunca captura mídia de outros usuários).
- **Passo 6 — Auditoria final**: verifica se os 3 vídeos foram gerados e estão íntegros; se algum faltar, regenera automaticamente apenas o faltante.

---

## Pré-requisitos

1. **Python 3.10+** instalado.
2. **Node.js / npx** instalado (para o bridge do MCP `veta-ia`).
3. **MCP `veta-ia`** configurado no seu cliente/IDE (Claude Desktop, Antigravity, Cursor, Windsurf, Codex, Gemini CLI, etc.):

```json
{
  "mcpServers": {
    "veta-ia": {
      "command": "npx",
      "args": [
        "-y",
        "-p",
        "https://mcp.vetabot.cloud/veta-mcp-bridge.tgz?v=1.0.2",
        "veta-mcp-bridge",
        "https://mcp.vetabot.cloud/mcp/veta-ia?api_key=SUA_API_KEY_VETA_IA"
      ]
    }
  }
}
```

---

## Como instalar em qualquer serviço

### 1. OpenBot (Orquestração Multi-Agente — 1 agente por etapa)

Basta enviar o arquivo `SKILL.md` (ou a URL do repositório `https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta`) para o **OpenBot** e pedir:
> *"Execute a skill workflow-titok-video criando um agente para cada etapa."*

O **Agente 0 (`agente-instalador`)** baixa automaticamente os scripts/prompts do GitHub na pasta atual se ainda não estiverem lá, faz a configuração interativa em Português (1º username da vitrine, 2º API Key) e, na execução seguinte, o Orquestrador dispara a cadeia completa de 6 agentes especializados com handoff JSON entre eles.

### 2. Instalação Universal (`npx skills add` — Claude, Cursor, Antigravity, Codex, Gemini CLI, Windsurf, OpenCode)

```bash
npx skills add talitasantos928j-a11y/skill-mirror-selfie-veta
```

### 3. Claude Code / Claude Desktop (Plugin direto do GitHub)

```text
/plugin marketplace add talitasantos928j-a11y/skill-mirror-selfie-veta
/plugin install workflow-titok-video
```

### 4. Clone direto dentro da pasta aberta (sem criar subpasta `skill-mirror-selfie-veta`)

Se a pasta estiver 100% vazia:
```bash
git clone https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git .
```
Se a IDE já tiver criado alguma pasta oculta (ex.: `.spec-ide`, `.vscode`):
```bash
git init -b main && git remote add origin https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git && git fetch origin main && git checkout -f origin/main -B main
```
*(No PowerShell do Windows, troque `&&` por `;`.)*

Funciona em **qualquer pasta** aberta no editor (não precisa se chamar `Titok`). Mesmo se você rodar apenas `git clone <url>` (criando a subpasta), ao executar `setup_environment.py` ele traz automaticamente `SKILL.md`, `scripts/`, `prompt_extração/` e `workspace/` para a raiz da pasta aberta!
- **Claude Code / Claude Desktop**: detecta automaticamente em `.claude/skills/workflow-titok-video/SKILL.md`.
- **Veta Code / Antigravity / Cursor / Codex / Gemini CLI / Windsurf**: detecta automaticamente em `skills/workflow-titok-video/SKILL.md`.

---

## Primeira execução (Instalação interativa em Português)

Abra a pasta desejada no seu agente/IDE e chame a skill (ex.: `/workflow-titok-video` ou *"Execute a skill workflow-titok-video"*).

Na **1ª vez**, o agente fará **apenas a instalação** dentro da própria pasta aberta:
1. Cria as pastas e copia scripts/prompts para a pasta atual do projeto.
2. Pergunta em português o **username da vitrine** e salva em `config/vitrine_username.txt`.
3. Pergunta em português a **API Key do ShopAnalytics** e salva em `config/shopanalytics_key.txt`.
4. Orienta a adicionar ao menos 1 foto da influenciadora em `assets/influencer/`.
5. Encerra sem rodar o Passo 1 — a partir da próxima chamada, o fluxo completo de produção já executa automaticamente.
