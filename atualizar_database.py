"""
atualizar_database.py - Script para criar/atualizar a base de dados
Execute: python atualizar_database.py
"""

# IMPORTANTE: Importar app DEPOIS dele estar completamente configurado
from app import app, db
# Importar modelos para que sejam reconhecidos
from models import Usuario, Ocorrencia, ArquivoOcorrencia, Mensagem

def atualizar_database():
    """Cria ou atualiza as tabelas do banco de dados"""
    
    with app.app_context():
        print("🔄 Iniciando atualização da base de dados...")
        print("-" * 60)
        
        try:
            # Criar todas as tabelas (se não existirem)
            db.create_all()
            
            print("\n✅ Base de dados atualizada com sucesso!")
            print("\n📊 Tabelas disponíveis:")
            print("  ✓ usuarios - Armazena usuários (cidadãos e atendentes)")
            print("  ✓ ocorrencias - Registra todas as ocorrências")
            print("     • Polícia Militar:")
            print("       - Roubo, Furto, Assalto")
            print("       - Acidente de Trânsito")
            print("       - Violência Doméstica")
            print("       - Perturbação da Ordem")
            print("       - Outros")
            print("     • Corpo de Bombeiros:")
            print("       - Incêndio, Resgate")
            print("       - Emergência Médica")
            print("       - Acidente com Produtos Químicos")
            print("       - Afogamento")
            print("       - Outros")
            print("  ✓ arquivos_ocorrencia - Armazena fotos/vídeos")
            print("  ✓ mensagens - Sistema de chat")
            
            print("\n🆕 Campos em 'ocorrencias':")
            print("  • tipo_emergencia (Polícia Militar / Corpo de Bombeiros)")
            print("  • tipo_ocorrencia (categoria específica)")
            print("  • prioridade (Baixa, Normal, Alta, Urgente)")
            print("  • nome_solicitante")
            print("  • telefone")
            print("  • observacoes")
            print("  • status (pendente, em_atendimento, concluida)")
            
            print("\n" + "=" * 60)
            print("✅ Sistema pronto para uso!")
            print("=" * 60)
            
        except Exception as e:
            print(f"\n❌ Erro ao atualizar base de dados:")
            print(f"   {e}")
            print("\nDetalhes do erro:")
            import traceback
            traceback.print_exc()
            return False
        
        return True

if __name__ == "__main__":
    atualizar_database()