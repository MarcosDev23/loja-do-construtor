from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    price: float
    category: str     # ex: "Elétrica"
    room: str         # ex: "Cozinha"
    short_desc: str
    image: Optional[str] = None

CATEGORIES = ["Elétrica", "Pintura", "Ferramentas", "Hidráulica", "Portas/Janelas"]
ROOMS = ["Quarto", "Cozinha", "Banheiro", "Área Externa", "Jardim", "Escritório"]

PRODUCTS: List[Product] = [
    Product(1, "Fita Isolante 20m", 12.90, "Elétrica", "Escritório", "Isolamento seguro para emendas.", image="products/eletrica/fita-isolante-20m.png"),
    Product(2, "Disjuntor 20A", 29.90, "Elétrica", "Cozinha", "Proteção elétrica padrão DIN.", image="products/eletrica/disjuntor-20a.png"),
    Product(3, "Tinta Acrílica Branco 18L", 189.90, "Pintura", "Quarto", "Cobertura e acabamento fosco.", image="products/pintura/tinta-branca.png"),
    Product(4, "Rolo de Pintura Anti-respingo", 24.90, "Pintura", "Quarto", "Mais controle e menos sujeira.", image="products/pintura/rolo-pintura.png"),
    Product(5, "Furadeira Impacto 650W", 219.90, "Ferramentas", "Área Externa", "Ideal para alvenaria e madeira.", image="products/ferramentas/furadeira-impacto.png"),
    Product(6, "Jogo de Chaves 6 peças", 39.90, "Ferramentas", "Escritório", "Kit básico para manutenção.", image="products/ferramentas/jogo-chaves.png"),
    Product(7, "Torneira Cozinha Parede", 79.90, "Hidráulica", "Cozinha", "Bica móvel e fácil instalação.", image="products/hidraulica/torneira.png"),
    Product(8, "Sifão Sanfonado Universal", 18.90, "Hidráulica", "Banheiro", "Vedação prática e compatível.", image="products/hidraulica/sifao.png"),
    Product(9, "Janela Basculante Alumínio", 229.90, "Portas/Janelas", "Banheiro", "Ventilação e durabilidade.", image="products/portas-janelas/janela.png"),
    Product(10, "Fechadura Externa", 89.90, "Portas/Janelas", "Área Externa", "Mais segurança para entrada.", image="products/portas-janelas/fechadura.png"),
]
