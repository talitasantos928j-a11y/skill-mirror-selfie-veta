# Workflow Titok Video — Veta IA (Claude Skill)

Skill plug-and-play preparada para **execução em escala** no **Claude Desktop** e **Claude Code**, automatizando a criação de vídeos verticais (`9:16`) de moda para TikTok/Reels usando **ShopAnalytics + MCP Veta IA**.

## O que a skill faz

- **Passo 0 — Auto-instalação**: cria automaticamente toda a estrutura em `~/Titok` (ou `TITOK_BASE_DIR`), copia scripts/prompts padrão, inicializa o histórico e verifica dependências.
- **Passo 1 — Busca inteligente sem repetição**: consulta Top Sellers (JSON bruto, sem `WebFetch`), bloqueia peças longas/volumosas automaticamente + validação visual e garante que nenhum produto se repita (`data/state/used_products.json`).
- **Passo 2 — Vitrine**: adiciona o produto escolhido automaticamente à vitrine via API ShopAnalytics.
- **Passo 3 — Extração estilo catálogo**: isola a peça superior (`nano_banana_2`) e salva permanentemente em `assets/products/{PRODUCT_ID}/catalogo_extraido.png`.
- **Passo 4 — Análise visual + Imagem combinada (`9:16`)**: analisa visualmente a peça extraída e a foto da influenciadora, decide automaticamente `[MANTER]` ou `[SUBSTITUIR]` a peça inferior e gera `output/{PRODUCT_ID}/imagens/combinada.jpg`.
- **Passo 5 — 3 Vídeos (`veo_3_1`)**: gera `gancho.mp4`, `corpo.mp4` e `cta.mp4` com isolamento estrito de `job_id` (nunca captura mídia de outros usuários).
- **Passo 6 — Auditoria final**: verifica se os 3 vídeos foram gerados e estão íntegros; se algum faltar, regenera automaticamente apenas o faltante.

---

## Pré-requisitos

1. **Python 3.10+** instalado.
2. **Node.js / npx** instalado (para o bridge do MCP `veta-ia`).
3. **MCP `veta-ia`** configurado no Claude Desktop (**Configurações → Desenvolvedor → Editar Config**):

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

## Como instalar via GitHub

### Opção 1: `git clone` (Claude Code / Claude Desktop — aba Code/Cowork)

```bash
git clone https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git ~/Titok
```

1. Abra a pasta `~/Titok` no Claude Code ou Claude Desktop.
2. Configure seus 2 itens pessoais (ver seção abaixo).
3. Execute `/workflow-titok-video`.

### Opção 2: Plugin do Claude direto do GitHub

No Claude Code:
```text
/plugin marketplace add talitasantos928j-a11y/skill-mirror-selfie-veta
/plugin install workflow-titok-video
```
Na primeira execução de `/workflow-titok-video`, o **Passo 0** cria automaticamente `~/Titok` com todos os scripts e prompts.

---

## Configuração inicial (apenas na 1ª vez)

1. **API Key do ShopAnalytics**: crie o arquivo `~/Titok/config/shopanalytics_key.txt` contendo apenas sua chave.
2. **Username da vitrine (opcional)**: crie `~/Titok/config/vitrine_username.txt` com seu usuário da vitrine (padrão: `thaianveta`).
3. **Fotos da influenciadora**: adicione ao menos 1 foto em `~/Titok/assets/influencer/` (pode organizar em subpastas como `Quarto 1/`, `Banheiro 1/`, etc.).

Para testar se está tudo pronto:
```bash
python ~/Titok/scripts/setup_environment.py
```
Quando retornar `"ready": true`, basta rodar `/workflow-titok-video` no Claude!
