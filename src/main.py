import os
from dotenv import load_dotenv
from src.database import inicializar_db, inserir_ou_atualizar_item, contar_itens
from src.collector import coletar_ultimos_itens
from src.notifier import enviar_alerta

def main():
    print("🚀 Iniciando Robot-Map...")
    
    # 1. Carrega variáveis de ambiente
    load_dotenv()
    
    # 2. Inicializa o banco de dados
    print("📦 Verificando banco de dados...")
    inicializar_db()
    total_antes = contar_itens()
    print(f"   Itens no banco antes da execução: {total_antes}")
    
    # 3. Coleta os dados da API
    print("🌐 Coletando dados do PNCP...")
    itens = coletar_ultimos_itens()
    
    if not itens:
        print("⚠️ Nenhum item encontrado na API.")
        enviar_alerta("⚠️ <b>Robot-Map</b>: Nenhum item encontrado na API hoje.")
        return
    
    print(f"✅ {len(itens)} itens coletados com sucesso.")
    
    # 4. Salva os itens no banco de dados
    print("💾 Salvando itens no banco de dados...")
    novos_ou_atualizados = 0
    for item in itens:
        # Prepara os dados no formato que o banco espera
        dados_item = {
            "cnpj": item.get("orgaoEntidade", {}).get("cnpj", "N/A"),
            "processo": item.get("numeroControlePncpCompra", "N/A"),
            "item_id": str(item.get("sequencialContrato", "N/A")),
            "descricao": item.get("tipoContrato", {}).get("nome", "N/A"),
            "valor_unitario": 0.0,  # Ajustar conforme a estrutura real da API
            "quantidade": 1,        # Ajustar conforme a estrutura real da API
            "data_abertura": item.get("dataAssinatura", "N/A"),
            "status": "Vigente",
        }
        
        if inserir_ou_atualizar_item(dados_item):
            novos_ou_atualizados += 1
            
    total_depois = contar_itens()
    print(f"   Itens no banco após a execução: {total_depois}")
    
    # 5. Envia alerta de sucesso no Telegram
    mensagem_sucesso = (
        f"✅ <b>Robot-Map: Execução Concluída!</b>\n\n"
        f"📊 <b>Resumo:</b>\n"
        f"• Itens coletados: {len(itens)}\n"
        f"• Salvos/Atualizados: {novos_ou_atualizados}\n"
        f"• Total no banco: {total_depois}"
    )
    
    print("📱 Enviando alerta no Telegram...")
    enviar_alerta(mensagem_sucesso)
    print("🏁 Robot-Map finalizado com sucesso!")

if __name__ == "__main__":
    main()