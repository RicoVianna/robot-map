import os
from dotenv import load_dotenv
from src.database import inicializar_db, inserir_ou_atualizar_item, contar_itens
from src.collector import coletar_ultimos_itens
from src.notifier import enviar_alerta

def main():
    print("🚀 Iniciando Robot-Map...")
    load_dotenv()
    
    print("📦 Verificando banco de dados...")
    inicializar_db()
    total_antes = contar_itens()
    print(f"   Itens no banco antes da execução: {total_antes}")
    
    print("🌐 Coletando dados do PNCP...")
    itens = coletar_ultimos_itens()
    
    if not itens:
        print("⚠️ Nenhum item encontrado na API com os filtros de hoje.")
        return
    
    print(f"✅ {len(itens)} itens coletados com sucesso.")
    print("💾 Salvando itens e preparando mensagens...")
    
    novos_ou_atualizados = 0
    mensagem_atual = "🚨 <b>ROBOT MAP V1 - NOVAS OPORTUNIDADES!</b>\n\n"
    contador_itens_na_mensagem = 0
    mensagens_enviadas = 0

    for item in itens:
        orgao_info = item.get("orgaoEntidade", {})
        unidade_info = item.get("unidadeOrgao", {})
        
        cidade = unidade_info.get("municipioNome") or orgao_info.get("endereco", {}).get("municipioNome") or "Cidade não informada"
        estado = unidade_info.get("ufSigla") or orgao_info.get("endereco", {}).get("ufSigla") or "UF"
        cnpj = orgao_info.get("cnpj", "CNPJ não informado")
        
        orgao = orgao_info.get("razaoSocial", "Órgão não informado")
        descricao = item.get("objetoCompra") or item.get("descricao", "Descrição não detalhada")
        valor = item.get("valorTotalEstimado", "Valor não informado")
        numero_controle = item.get("numeroControlePNCP", "")
        
        link = f"https://pncp.gov.br/app/contratacoes/detalhe?numeroControlePncp={numero_controle}" if numero_controle else "Link não disponível"
        
        dados_item = {
            "cnpj": cnpj,
            "processo": numero_controle,
            "item_id": str(item.get("sequencialContrato", "N/A")),
            "descricao": str(descricao)[:100],
            "valor_unitario": float(valor) if isinstance(valor, (int, float)) else 0.0,
            "quantidade": 1,
            "data_abertura": item.get("dataPublicacaoPncp", "N/A"),
            "status": "Aberto/Recente",
        }
        
        if inserir_ou_atualizar_item(dados_item):
            novos_ou_atualizados += 1
            
            # Adiciona o item à mensagem atual
            mensagem_atual += (
                f"📍 <b>Local:</b> {cidade} - {estado}\n"
                f"🆔 <b>CNPJ:</b> {cnpj}\n"
                f"🏢 <b>Órgão:</b> {orgao}\n"
                f"📦 <b>Objeto:</b> {descricao}\n"
                f"💰 <b>Valor:</b> R$ {valor}\n"
                f"🔗 <a href='{link}'>Ver no PNCP</a>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
            )
            contador_itens_na_mensagem += 1
            
            # SE CHEGOU A 10 ITENS, ENVIA A MENSAGEM E COMEÇA UMA NOVA
            if contador_itens_na_mensagem >= 10:
                mensagem_atual += f"\n📊 <i>(Parte {mensagens_enviadas + 1} de {(len(itens) // 10) + 1})</i>"
                enviar_alerta(mensagem_atual)
                mensagens_enviadas += 1
                
                # Reseta para a próxima mensagem
                mensagem_atual = "🚨 <b>ROBOT MAP V1 - CONTINUAÇÃO:</b>\n\n"
                contador_itens_na_mensagem = 0

    # ENVIA O RESTO QUE SOUBR (se houver menos de 10 itens no final)
    if contador_itens_na_mensagem > 0:
        mensagem_atual += f"\n📊 <b>Resumo Final:</b>\n• Oportunidades filtradas: {len(itens)}\n• Total no banco: {contar_itens()}"
        enviar_alerta(mensagem_atual)
        mensagens_enviadas += 1
        
    print(f"📱 {mensagens_enviadas} mensagem(ns) enviada(s) com sucesso no Telegram.")
    print("🏁 Robot-Map finalizado com sucesso!")

if __name__ == "__main__":
    main()
