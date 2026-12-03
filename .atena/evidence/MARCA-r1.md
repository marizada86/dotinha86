# B-001 · Dotinha86 e Dotinha+

03/12/2026 · [PLAN-DOTA86-036 r3](../specs/SPEC-DOTA86-046/plan.md) · baseline `785320c`

**Implementado localmente.** Dotinha86 aparece no título da aba, login, navegação, créditos e textos atuais do jogo. Dotinha+ aparece no cartão da conta, cabeçalho, Perfil, Loja, planos, Fundador, Guia e Manual. A API devolve o novo nome nos rótulos dos três planos. Avisos ativos com o nome anterior são atualizados na resposta da API, sem regravar o texto ou alterar os avisos encerrados. A documentação ativa e o texto local do aviso do Discord foram atualizados.

**Compatibilidade conferida.** Os três identificadores de produto, preços, prazos e atributos comerciais são iguais aos da baseline. O lote não altera migrações, autenticação, rotas ou chaves de armazenamento. As ocorrências remanescentes do nome anterior estão no histórico, na leitura de avisos legados e no rótulo interno da opção de audiência do Django, associado à migração 0032. O catálogo do Marizverso está previsto no B-004.

**Validação executada.** Os 12 scripts web passaram. Repetidas as checagens de Conta e Guia após os últimos ajustes. Passaram também as comparações isoladas do catálogo de produtos e da resposta de avisos ativos e encerrados. Build de conferência gerado com Vite 8.0.13 de uma instalação local disponível. O build com as versões do lockfile ficou pendente porque `npm ci` não alcançou o registro do npm.

**Validação pendente.** O navegador integrado não alcançou o servidor local de teste. Ainda faltam conferir a interface a 360, 390 e 1440 px e exercitar login, teclado e sessão no ambiente executável. O checkpoint permanece no B-001. Próximo lote: B-002, com migração e validação da Batalha rápida, após a liberação correspondente.

**Revalidação.** Com o Compose isolado na porta 5174, o usuário confirmou o login e a sessão foi carregada em outra aba. Conferi o nome Dotinha86 e a página Dotinha+ e Marizetes em 360, 390 e 1440 px, sem estouro horizontal na página. A Loja também exibiu Baú Dotinha86 e os limites de Dotinha+. Em 390 px, o menu abriu por Enter e fechou por Esc, devolvendo o foco ao botão. Aceite local do B-001 registrado.
