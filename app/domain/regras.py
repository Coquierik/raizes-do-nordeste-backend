class RegraErro(Exception):
    def __init__(self,mensagem,codigo=409):
        super().__init__(mensagem)
        self.codigo=codigo

def validar_saldo(saldo,quantidade):
    if saldo < quantidade:
        raise RegraErro('Estoque insuficiente')
