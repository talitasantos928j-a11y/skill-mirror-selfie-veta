# Skill Mirror Selfie — Veta IA (`workflow-titok-video`)

Workflow automatizado em escala para criar vídeos verticais (`9:16`) de moda para TikTok/Reels usando **ShopAnalytics** + **MCP Veta IA** (`nano_banana_2` e `veo_3_1`), pronto para uso no **Claude Desktop** e **Claude Code**.

## O que a skill faz

0. **Auto-instalação do ambiente**: cria as pastas, instala `requests`, solicita sua API Key do ShopAnalytics e seu usuário da vitrine e salva tudo em `config/`.
1. **Busca Top Seller inédito**: consulta a API ShopAnalytics em JSON bruto, filtra peças longas/volumosas e impede repetição via histórico permanente (`data/state/used_products.json`).
2. **Adiciona à vitrine**: adiciona automaticamente o produto escolhido à vitrine do usuário no ShopAnalytics.
3. **Extração estilo catálogo**: isola a peça superior com `nano_banana_2` (`prompt_extração/extrair.txt`) e salva permanentemente em `assets/products/{PRODUCT_ID}/catalogo_extraido.png`.
4. **Análise visual + Imagem combinada (`9:16`)**: analisa visualmente a peça extraída + foto da influenciadora, decide automaticamente `[MANTER]` ou `[SUBSTITUIR]` a peça inferior e gera `output/{PRODUCT_ID}/imagens/combinada.jpg`.
5. **Geração dos 3 vídeos (`veo_3_1`)**: gera `gancho.mp4`, `corpo.mp4` e `cta.mp4` usando os prompts JSON em `workspace/prompts/` com isolamento estrito de `job_id`.
6. **Auditoria final**: verifica se os 3 vídeos existem e são válidos; se algum faltar, regenera automaticamente apenas o que faltou.

---

## Instalação Rápida

### 1. Clonar o repositório
```bash
git clone https://github.com/talitasantos928j-a11y/skill-mirror-selfie-veta.git
cd skill-mirror-selfie-veta
```

### 2. Adicionar suas fotos da influenciadora
Coloque as fotos da sua influenciadora dentro de `assets/influencer/` (pode organizar em subpastas como `Quarto 1/`, `Banheiro 1/`, etc.).

### 3. Configurar o MCP `veta-ia` no Claude Desktop
Em **Claude Desktop → Configurações → Desenvolvedor → Editar Config** (`claude_desktop_config.json`), adicione seu servidor MCP `veta-ia`:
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

### 4. Usar a skill
- **Claude Code / Claude Desktop (aba Code/Cowork)**: abra a pasta clonada e execute `/workflow-titok-video`.
- Na primeira execução, o **Passo 0** pedirá sua **API Key do ShopAnalytics** e seu **username da vitrine** e salvará automaticamente em `config/`.
