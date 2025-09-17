
def arredonda_2(valor):
    v = round(float(valor) + 1e-12, 2)
    return 0.0 if abs(v) < 0.005 else v

class EntradaUsuario:
    @staticmethod
    def ler_float_positivo(mensagem, permitir_vazio=False):
        while True:
            s = input(mensagem).strip().replace(',', '.')
            if permitir_vazio and s == "":
                return None
            try:
                v = float(s)
                if v <= 0:
                    print("Informe número > 0.")
                    continue
                return arredonda_2(v)
            except ValueError:
                print("Valor inválido. Ex.: 12.50")

    @staticmethod
    def ler_indice_nao_negativo(mensagem):
        while True:
            s = input(mensagem).strip()
            try:
                v = int(s)
                if v < 0:
                    print("Informe inteiro ≥ 0.")
                    continue
                return v
            except ValueError:
                print("Valor inválido. Ex.: 0")

    @staticmethod
    def ler_opcao(mensagem, opcoes, permitir_vazio=False):
        opcoes_lower = {o.lower(): o for o in opcoes}
        while True:
            s = input(mensagem).strip().lower()
            if permitir_vazio and s == "":
                return ""
            if s in opcoes_lower:
                return opcoes_lower[s]
            print("Opções:", ", ".join(opcoes))

class CalculadoraDeArea:
    @staticmethod
    def calcular_area_m2(forma, medida1, medida2):
        if forma == "retangulo":
            return arredonda_2(medida1 * medida2)
        elif forma == "triangulo":
            return arredonda_2((medida1 * medida2) / 2.0)
        else:
            raise ValueError("Forma desconhecida.")

class RegistroAplicacao:
    def __init__(self, id_registro, cultura, forma, medida1, medida2, produto, dosagem_l_m2):
        self.id = id_registro
        self.cultura = cultura
        self.forma = forma
        self.medida1 = medida1
        self.medida2 = medida2
        self.produto = produto
        self.dosagem_l_m2 = dosagem_l_m2
        self.area_m2 = 0.0
        self.total_litros = 0.0

class ServicoDeAplicacao:
    def __init__(self, calculadora_area):
        self.calculadora_area = calculadora_area

    def recalcular(self, registro):
        registro.area_m2 = self.calculadora_area.calcular_area_m2(
            registro.forma, registro.medida1, registro.medida2
        )
        registro.total_litros = arredonda_2(registro.dosagem_l_m2 * registro.area_m2)

class RepositorioRegistros:
    def __init__(self, servico_aplicacao):
        self._registros = []
        self._proximo_id = 1
        self._svc = servico_aplicacao

    def adicionar(self, cultura, forma, medida1, medida2, produto, dosagem_l_m2):
        reg = RegistroAplicacao(
            self._proximo_id, cultura, forma, medida1, medida2, produto, dosagem_l_m2
        )
        self._svc.recalcular(reg)
        self._registros.append(reg)
        self._proximo_id += 1
        return reg

    def obter_todos(self):
        return self._registros

    def obter_por_indice(self, indice):
        if 0 <= indice < len(self._registros):
            return self._registros[indice]
        return None

    def remover_por_indice(self, indice):
        if 0 <= indice < len(self._registros):
            del self._registros[indice]
            return True
        return False

    def listar_produtos_unicos(self):
        vistos, ordem = set(), []
        for r in self._registros:
            if r.produto not in vistos:
                vistos.add(r.produto)
                ordem.append(r.produto)
        return ordem

    def indices_por_produto(self, nome_produto):
        return [i for i, r in enumerate(self._registros) if r.produto == nome_produto]

class Apresentador:
    @staticmethod
    def cabecalho():
        print("\n=== FarmTech Solutions • Agricultura Digital ===")

    @staticmethod
    def exibir_linha(indice, reg: RegistroAplicacao):
        if reg.forma == "retangulo":
            dim_txt = f"Larg {reg.medida1:.2f} x Comp {reg.medida2:.2f} m"
        else:
            dim_txt = f"Base {reg.medida1:.2f} x Alt {reg.medida2:.2f} m"
        print(
            f"{indice:03d} | ID {reg.id:04d} | {reg.cultura:<14} | {reg.forma:<9} | "
            f"{dim_txt:<28} | {reg.area_m2:.2f} m² | {reg.produto:<15} | "
            f"{reg.dosagem_l_m2:.2f} L/m² | {reg.total_litros:.2f} L"
        )

    @staticmethod
    def exibir_lista_curta(registros):
        if not registros:
            print("Não há registros.")
            return
        for i, r in enumerate(registros):
            print(f"[{i}] ID {r.id:04d} • {r.cultura} • {r.produto} • {r.total_litros:.2f} L")

    @staticmethod
    def relatorio(registros):
        Apresentador.cabecalho()
        if not registros:
            print("Não há registros cadastrados.")
            return
        print("\nIDx | ID     | Cultura        | Forma     | Dimensões                   | Área (m²)    | Produto         | Dosagem     | Total Área")
        print("-" * 150)
        for i, r in enumerate(registros):
            Apresentador.exibir_linha(i, r)

class SeletorDeRegistro:
    def __init__(self, repo: RepositorioRegistros):
        self.repo = repo

    def escolher_indice_para(self, acao_nome):
        regs = self.repo.obter_todos()
        if not regs:
            print(f"Não há registros para {acao_nome}.")
            return None

        print("\nSeleção de registro:")
        print("[1] Por índice (lista completa)")
        print("[2] Por produto (filtrar)")
        modo = EntradaUsuario.ler_opcao("Opção: ", {"1", "2"})
        if modo == "1":
            Apresentador.exibir_lista_curta(regs)
            idx = EntradaUsuario.ler_indice_nao_negativo("\nInforme o índice do registro: ")
            if 0 <= idx < len(regs):
                return idx
            print("Índice fora do intervalo.")
            return None

        produtos = self.repo.listar_produtos_unicos()
        if not produtos:
            print("Sem produtos.")
            return None
        print("\n--- Produtos ---")
        for n, p in enumerate(produtos, 1):
            print(f"[{n}] {p}")
        n = EntradaUsuario.ler_indice_nao_negativo("Escolha o número do produto: ")
        if n < 1 or n > len(produtos):
            print("Opção inválida.")
            return None
        nome = produtos[n - 1]
        indices = self.repo.indices_por_produto(nome)
        print(f"\nRegistros com produto '{nome}':")
        print("-" * 150)
        for i in indices:
            Apresentador.exibir_linha(i, regs[i])
        idx = EntradaUsuario.ler_indice_nao_negativo("\nInforme o índice GLOBAL desejado: ")
        if idx in indices:
            return idx
        print("Índice não corresponde aos listados.")
        return None

class CasoDeUso:
    def __init__(self, repo: RepositorioRegistros, svc: ServicoDeAplicacao):
        self.repo = repo
        self.svc = svc
        self.seletor = SeletorDeRegistro(repo)

    def inserir(self):
        Apresentador.cabecalho()
        print("\n>>> Inserir novo registro (vários produtos na mesma área)")
        print("[1] Milho (retângulo) | [2] Cana-de-açúcar (triângulo)")
        op = EntradaUsuario.ler_opcao("Opção: ", {"1", "2"})
        cultura = "Milho" if op == "1" else "Cana-de-açúcar"
        forma = "retangulo" if op == "1" else "triangulo"

        if forma == "retangulo":
            medida1 = EntradaUsuario.ler_float_positivo("Largura (m): ")
            medida2 = EntradaUsuario.ler_float_positivo("Comprimento (m): ")
        else:
            medida1 = EntradaUsuario.ler_float_positivo("Base (m): ")
            medida2 = EntradaUsuario.ler_float_positivo("Altura (m): ")

        inseridos = 0
        while True:
            produto = input("\nProduto (nome): ").strip() or "Produto"
            dose = EntradaUsuario.ler_float_positivo("Dosagem (L/m²): ")
            self.repo.adicionar(cultura, forma, medida1, medida2, produto, dose)
            inseridos += 1
            if input("Adicionar outro produto para esta área? (s/N): ").strip().lower() != "s":
                break
        print(f"\n{inseridos} registro(s) inserido(s). Consulte o Relatório (menu 2).")

    def relatorio(self):
        Apresentador.relatorio(self.repo.obter_todos())

    def atualizar(self):
        Apresentador.cabecalho()
        print("\n>>> Atualizar registro")
        idx = self.seletor.escolher_indice_para("atualizar")
        if idx is None:
            return
        reg = self.repo.obter_por_indice(idx)
        if reg is None:
            print("Registro não encontrado.")
            return

        print("\nCultura/Forma (Enter para manter)")
        print("[1] Milho (retângulo) | [2] Cana-de-açúcar (triângulo)")
        op = EntradaUsuario.ler_opcao("Opção (vazio=manter): ", {"1", "2"}, permitir_vazio=True)
        if op == "1":
            reg.cultura = "Milho"
            reg.forma = "retangulo"
        elif op == "2":
            reg.cultura = "Cana-de-açúcar"
            reg.forma = "triangulo"

        if reg.forma == "retangulo":
            nv = EntradaUsuario.ler_float_positivo(f"Largura (m) atual {reg.medida1:.2f}: ", permitir_vazio=True)
            if nv is not None:
                reg.medida1 = nv
            nv = EntradaUsuario.ler_float_positivo(f"Comprimento (m) atual {reg.medida2:.2f}: ", permitir_vazio=True)
            if nv is not None:
                reg.medida2 = nv
        else:
            nv = EntradaUsuario.ler_float_positivo(f"Base (m) atual {reg.medida1:.2f}: ", permitir_vazio=True)
            if nv is not None:
                reg.medida1 = nv
            nv = EntradaUsuario.ler_float_positivo(f"Altura (m) atual {reg.medida2:.2f}: ", permitir_vazio=True)
            if nv is not None:
                reg.medida2 = nv

        novo_produto = input(f"Produto atual '{reg.produto}'. Novo (vazio=manter): ").strip()
        if novo_produto:
            reg.produto = novo_produto

        nv = EntradaUsuario.ler_float_positivo(f"Dosagem (L/m²) atual {reg.dosagem_l_m2:.2f}: ", permitir_vazio=True)
        if nv is not None:
            reg.dosagem_l_m2 = nv

        self.svc.recalcular(reg)
        print("\nRegistro atualizado.")

    def deletar(self):
        Apresentador.cabecalho()
        print("\n>>> Deletar registro")
        regs = self.repo.obter_todos()
        if not regs:
            print("Não há registros para deletar.")
            return

        print("\n[1] Por índice | [2] Por produto (um ou todos)")
        modo = EntradaUsuario.ler_opcao("Opção: ", {"1", "2"})
        if modo == "1":
            Apresentador.exibir_lista_curta(regs)
            idx = EntradaUsuario.ler_indice_nao_negativo("\nInforme o índice: ")
            if 0 <= idx < len(regs):
                if input(f"Confirma excluir índice [{idx}]? (s/N): ").strip().lower() == "s":
                    self.repo.remover_por_indice(idx)
                    print("Removido.")
            else:
                print("Índice inválido.")
            return

        produtos = self.repo.listar_produtos_unicos()
        if not produtos:
            print("Sem produtos.")
            return
        for n, p in enumerate(produtos, 1):
            print(f"[{n}] {p}")
        n = EntradaUsuario.ler_indice_nao_negativo("Produto nº: ")
        if n < 1 or n > len(produtos):
            print("Opção inválida.")
            return
        nome = produtos[n - 1]
        ids_prod = self.repo.indices_por_produto(nome)
        for i in ids_prod:
            Apresentador.exibir_linha(i, regs[i])
        print("\n[1] Deletar UM registro deste produto")
        print("[2] Deletar TODOS deste produto")
        ac = EntradaUsuario.ler_opcao("Opção: ", {"1", "2"})
        if ac == "1":
            idx = EntradaUsuario.ler_indice_nao_negativo("Índice GLOBAL a deletar: ")
            if idx in ids_prod and input(f"Confirmar [{idx}]? (s/N): ").strip().lower() == "s":
                self.repo.remover_por_indice(idx)
                print("Removido.")
            else:
                print("Índice não corresponde aos listados.")
        else:
            if input(f"Confirma excluir {len(ids_prod)} registro(s) de '{nome}'? (s/N): ").strip().lower() == "s":
                for i in sorted(ids_prod, reverse=True):
                    self.repo.remover_por_indice(i)
                print(f"Removidos {len(ids_prod)} registro(s).")

class Aplicacao:
    def __init__(self):
        self.calculadora = CalculadoraDeArea()
        self.servico = ServicoDeAplicacao(self.calculadora)
        self.repo = RepositorioRegistros(self.servico)
        self.casodeuso = CasoDeUso(self.repo, self.servico)

    def executar(self):
        while True:
            Apresentador.cabecalho()
            print("\n[1] Inserir novo registro")
            print("[2] Relatório (listar)")
            print("[3] Atualizar registro (por índice ou produto)")
            print("[4] Deletar registro (por índice ou produto)")
            print("[0] Sair")
            op = input("Escolha: ").strip()
            if op == "1":
                self.casodeuso.inserir(); input("\nPressione ENTER para continuar...")
            elif op == "2":
                self.casodeuso.relatorio(); input("\nPressione ENTER para continuar...")
            elif op == "3":
                self.casodeuso.atualizar(); input("\nPressione ENTER para continuar...")
            elif op == "4":
                self.casodeuso.deletar(); input("\nPressione ENTER para continuar...")
            elif op == "0":
                print("\nDica: Cadastre registros e gere o relatório no menu 2.")
                break
            else:
                print("Opção inválida."); input("\nPressione ENTER para continuar...")

if __name__ == "__main__":
    Aplicacao().executar()
