# Auto Elétrica GP - Landing Page Flask

Landing page moderna com painel administrativo, formulário de orçamento, galeria com upload em volume e PostgreSQL.

## Rodar local

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export SECRET_KEY="troque"
export ADMIN_PASSWORD="sua-senha"
python app.py
```

Acesse:
- Site: `http://localhost:5000`
- Admin: `http://localhost:5000/admin`
- Usuário: `admin`
- Senha: valor de `ADMIN_PASSWORD`

## Variáveis de ambiente Railway

```env
DATABASE_URL=${{Postgres.DATABASE_URL}}
SECRET_KEY=gere-uma-chave-forte
ADMIN_PASSWORD=sua-senha-forte
UPLOAD_FOLDER=/app/uploads
WHATSAPP_NUMBER=5549999782114
FLASK_ENV=production
```

## Volume Railway

Crie um volume e monte em:

```txt
/app/uploads
```

As imagens da galeria e o vídeo do hero são salvos nessa pasta. O caminho fica salvo no PostgreSQL.

## Hero em vídeo

No painel admin, envie um arquivo `.mp4`, `.webm` ou `.mov` no campo **Vídeo do hero**. Ele será exibido como fundo do topo do site.

## PostgreSQL

O app cria as tabelas automaticamente no primeiro acesso. Em produção, conecte o PostgreSQL do Railway usando a variável `DATABASE_URL` privada do serviço.

## Estrutura principal

- `app.py`: rotas públicas e admin
- `models.py`: BusinessInfo, Lead, GalleryImage, Review
- `templates/`: páginas do site e painel
- `static/`: CSS, JS, logo e assets
- `uploads/`: pasta local/volume para mídia enviada pelo admin
