import telebot
import cumprimeto_de_metas as cm
import tratamento_de_dados as td
import os

# = Botão Cumprimento de Metas =

def metas_portabilidade(botmessage):
    
    import Integracao_Botoes as ib
    bot = ib.bot

    msg = bot.send_message(botmessage.chat.id, 'Digite a Meta da Portabilidade da Loja (ex: 2.500.000,00): ')
    bot.register_next_step_handler(msg, metas_margem, botmessage)

def metas_margem(mensagem, botmessage):
    
    import Integracao_Botoes as ib
    bot = ib.bot

    portabilidade = parse_float(mensagem.text)
    if portabilidade == None:
        bot.send_message(botmessage.chat.id, 'Valor Inválido!')
        return
    msg = bot.send_message(botmessage.chat.id, 'Digite a Meta da Margem da Loja (ex: 1.000.000,00): ')
    bot.register_next_step_handler(msg, retorno, botmessage, portabilidade)

def retorno(mensagem, botmessage, portabilidade):

    margem = parse_float(mensagem.text)
    if margem == None:
        bot.send_message(botmessage.chat.id, 'Valor Inválido!')
        return

    import Integracao_Botoes as ib
    bot = ib.bot
    
    resultado_tabela = cm.cumprimento_metas(td.tratamento(), margem, portabilidade)
    ib.salvar_dataframe_csv(resultado_tabela, 'Cumprimento_metas.xlsx')
    caminho_completo = os.path.join('data', 'Cumprimento_metas.xlsx')
    ib.enviar_arquivo(resultado_tabela, caminho_completo, botmessage)





# = Botão Comissao da Loja =

    
def taxa_margem(botmessage):
    import Integracao_Botoes as ib

    infos = {}
    msg = ib.bot.send_message(botmessage.chat.id, 'Digite a Taxa Mínima da Margem para Comissão da Loja (ex: 1.8):')
    ib.bot.register_next_step_handler(msg, receber_comissao_loja, botmessage, infos, 'taxa_margem')


def receber_comissao_loja(mensagem, botmessage, infos: dict, campo: str):
    import Integracao_Botoes as ib

    valor = parse_float(mensagem.text)
    if valor is None:
        ib.bot.send_message(botmessage.chat.id, 'Valor inválido!')
        return

    infos[campo] = valor / 100
    proximos = {
        'taxa_margem': ('taxa_port', 'Digite a Taxa Mínima da Portabilidade para Comissão da Loja (ex: 1.3):'),
        'taxa_port': ('coef_margem', 'Digite o Coeficiente de Comissão da Margem da Loja em % (ex: 5.0:'),
        'coef_margem': ('coef_port', 'Digite o Coeficiente de Comissão da Portabilidade da Loja em % (ex: 1.5):'),
    }

    if campo in proximos:
        proximo_campo, pergunta = proximos[campo]
        msg = ib.bot.send_message(botmessage.chat.id, pergunta)
        ib.bot.register_next_step_handler(msg, receber_comissao_loja, botmessage, infos, proximo_campo)
        return

    dados = td.tratamento()
    tabela = ib.verifica_loja(dados, infos['taxa_margem'], infos['taxa_port'])
    resultado_tabela = ib.comissao_loja(tabela, infos['coef_margem'], infos['coef_port'])
    ib.salvar_dataframe_csv(resultado_tabela, 'Comissão_Loja.xlsx')
    caminho_completo = os.path.join('data', 'Comissão_Loja.xlsx')
    ib.enviar_arquivo(resultado_tabela, caminho_completo, botmessage)


def chamar_atendente(botmessage):
    import Integracao_Botoes as ib

    infos = dict()
    msg = mensagem_pedido(botmessage, "taxa_margem")
    ib.bot.register_next_step_handler(msg, receber_mensagem, botmessage, infos, "taxa_margem")

def mensagem_pedido(botmessage, info_receber: str):
    import Integracao_Botoes as ib

    match info_receber:
        case "taxa_margem": return ib.bot.send_message(botmessage.chat.id, "Digite a Taxa Mínima da Margem para Comissao das Atendentes (ex: 1.8):")
        case "taxa_port": return ib.bot.send_message(botmessage.chat.id, "Digite a Taxa Mínima da Portabilidade para Comissao das Atendentes (ex: 1.3):")
        case "coef_margem": return ib.bot.send_message(botmessage.chat.id, "Digite o Coeficiente de Comissão da Margem das Atendentes em % (ex: 0.5):")
        case "coef_port": return ib.bot.send_message(botmessage.chat.id, "Digite o Coeficiente de Comissão da Portabilidade das Atendentes em % (ex: 0.5):")
        case "meta_margem": return ib.bot.send_message(botmessage.chat.id, "Digite a Meta da Portabilidade da Loja (ex: 2.500.000,00):")
        case "meta_port": return ib.bot.send_message(botmessage.chat.id, "Digite a Meta da Margem da Loja (ex: 1.000.000,00):")

def receber_mensagem(mensagem, botmessage, infos: dict, info_receber: str):
    import Integracao_Botoes as ib
    
    match info_receber:
        case "taxa_margem":
            valor = parse_float(mensagem.text)
            if valor == None:
                ib.bot.send_message(botmessage.chat.id, "Valor Inválido!")
                return
            valor = valor / 100
            infos[info_receber] = valor
            msg = mensagem_pedido(botmessage, "taxa_port")
            ib.bot.register_next_step_handler(msg, receber_mensagem, botmessage, infos, "taxa_port")
        case "taxa_port":
            valor = parse_float(mensagem.text)
            if valor == None:
                ib.bot.send_message(botmessage.chat.id, "Valor Inválido!")
                return
            valor = valor / 100
            infos[info_receber] = valor
            msg = mensagem_pedido(botmessage, "coef_margem")
            ib.bot.register_next_step_handler(msg, receber_mensagem, botmessage, infos, "coef_margem")
        case "coef_margem":
            valor = parse_float(mensagem.text)
            if valor == None:
                ib.bot.send_message(botmessage.chat.id, "Valor Inválido!")
                return
            infos[info_receber] = valor / 100
            msg = mensagem_pedido(botmessage, "coef_port")
            ib.bot.register_next_step_handler(msg, receber_mensagem, botmessage, infos, "coef_port")
        case "coef_port":
            valor = parse_float(mensagem.text)
            if valor == None:
                ib.bot.send_message(botmessage.chat.id, "Valor Inválido!")
                return
            infos[info_receber] = valor / 100
            msg = mensagem_pedido(botmessage, "meta_margem")
            ib.bot.register_next_step_handler(msg, receber_mensagem, botmessage, infos, "meta_margem")
        case "meta_margem":
            valor = parse_float(mensagem.text)
            if valor == None:
                ib.bot.send_message(botmessage.chat.id, "Valor Inválido!")
                return
            infos[info_receber] = valor
            msg = mensagem_pedido(botmessage, "meta_port")
            ib.bot.register_next_step_handler(msg, receber_mensagem, botmessage, infos, "meta_port")
        case "meta_port":
            valor = parse_float(mensagem.text)
            if valor == None:
                ib.bot.send_message(botmessage.chat.id, "Valor Inválido!")
                return
            infos[info_receber] = valor
            dados = td.tratamento()
            tabela = ib.verifica_atendentes(ib.contrato_elegivel(dados, True), infos['taxa_margem'], infos['taxa_port'])
            # A função recebe (meta_margem, meta_portabilidade).
            resultado_tabela = ib.comissao_atendente(
                tabela,
                ib.cumprimento_metas(dados, infos['meta_port'], infos['meta_margem']),
                infos['coef_margem'],
                infos['coef_port']
            )
            ib.salvar_dataframe_csv(resultado_tabela, 'Comissao_Atendentes.xlsx')
            caminho_completo = os.path.join('data', 'Comissao_Atendentes.xlsx')
            ib.enviar_arquivo(resultado_tabela, caminho_completo, botmessage)


def parse_float(string: str):
    try:   
        return float(string)
    except:
        return None
