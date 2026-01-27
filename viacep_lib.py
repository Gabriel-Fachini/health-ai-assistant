"""
Library for Brazilian CEP (postal code) lookup using the ViaCEP API.

ViaCEP is a free API from the Brazilian Postal Service that allows querying
address information from a CEP (postal code).

Documentation: https://viacep.com.br/
"""

import logging
import re
from typing import Dict
import requests
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
)

logger = logging.getLogger(__name__)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, max=10),
    retry=retry_if_exception_type((requests.exceptions.RequestException,)),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True,
)
def consultar_cep(cep: str) -> Dict:
    """
    Query address information by CEP from the ViaCEP API.
    
    The function automatically retries on network failures,
    attempting up to 3 times with exponential backoff.
    
    Args:
        cep: Brazilian CEP (with or without formatting)
             Examples: "01310-100", "01310100"
    
    Returns:
        Dictionary with address information:
        {
            "cep": "01310-100",
            "logradouro": "Avenida Paulista",
            "complemento": "",
            "bairro": "Bela Vista",
            "localidade": "São Paulo",
            "uf": "SP",
            "ibge": "3550308",
            "gia": "1004",
            "ddd": "11",
            "siafi": "7107"
        }
    
    Raises:
        ValueError: If the CEP is not found or is invalid
        requests.RequestException: If there is an HTTP request error
    
    Example:
        >>> data = consultar_cep("01310-100")
        >>> print(f"{data['logradouro']}, {data['localidade']}/{data['uf']}")
        Avenida Paulista, São Paulo/SP
    """
    # Remove non-numeric characters from CEP
    cep_limpo = re.sub(r'[^0-9]', '', cep)
    
    if len(cep_limpo) != 8:
        raise ValueError(f"CEP must have 8 digits. Received: {cep}")
    
    # Build ViaCEP API URL
    url = f"https://viacep.com.br/ws/{cep_limpo}/json/"
    
    logger.info(f"Querying CEP: {cep_limpo}")
    
    # Make request to the API
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    
    # Parse JSON response
    dados = response.json()
    
    # ViaCEP returns {"erro": true} when CEP does not exist
    if "erro" in dados and dados["erro"]:
        raise ValueError(f"CEP {cep} not found")
    
    logger.info(f"CEP {cep_limpo} found: {dados.get('logradouro', 'N/A')}, {dados.get('localidade', 'N/A')}/{dados.get('uf', 'N/A')}")
    
    return dados


def formatar_cep(cep: str) -> str:
    """
    Format CEP to Brazilian standard 12345-678.
    
    Removes all non-numeric characters and adds the hyphen
    in the correct position.
    
    Args:
        cep: CEP with or without formatting
    
    Returns:
        CEP formatted in the 12345-678 pattern
    
    Raises:
        ValueError: If the CEP does not have 8 digits
    
    Example:
        >>> formatar_cep("01310100")
        '01310-100'
        >>> formatar_cep("01310-100")
        '01310-100'
        >>> formatar_cep("  01310 100  ")
        '01310-100'
    """
    # Remove non-numeric characters
    cep_limpo = re.sub(r'[^0-9]', '', cep)
    
    if len(cep_limpo) != 8:
        raise ValueError(f"CEP must have 8 digits. Received: {cep}")
    
    # Format: 12345-678
    return f"{cep_limpo[:5]}-{cep_limpo[5:]}"


def validar_formato_cep(cep: str) -> bool:
    """
    Validate CEP format without querying the API.
    
    Only checks if the CEP has 8 numeric digits,
    without validating if the CEP actually exists.
    
    Args:
        cep: CEP to validate
    
    Returns:
        True if format is valid, False otherwise
    
    Example:
        >>> validar_formato_cep("01310-100")
        True
        >>> validar_formato_cep("01310100")
        True
        >>> validar_formato_cep("123")
        False
        >>> validar_formato_cep("ABCDEFGH")
        False
    """
    # Remove non-numeric characters
    cep_limpo = re.sub(r'[^0-9]', '', cep)
    
    # Validate if it has exactly 8 digits
    return len(cep_limpo) == 8


def extrair_dados_endereco(dados_cep: Dict) -> Dict:
    """
    Extract and format ViaCEP data to the format used in the Patient model.
    
    Converts the fields returned by the ViaCEP API to the field names
    used in the application's Patient model.
    
    Args:
        dados_cep: Dictionary returned by the ViaCEP API
    
    Returns:
        Dictionary with fields in Patient format:
        {
            "street": "Avenida Paulista",
            "city": "São Paulo",
            "state": "SP",
            "cep": "01310-100"
        }
    
    Example:
        >>> dados_viacep = consultar_cep("01310-100")
        >>> endereco = extrair_dados_endereco(dados_viacep)
        >>> print(endereco)
        {
            'street': 'Avenida Paulista',
            'city': 'São Paulo',
            'state': 'SP',
            'cep': '01310-100'
        }
    """
    return {
        "street": dados_cep.get("logradouro", ""),
        "city": dados_cep.get("localidade", ""),
        "state": dados_cep.get("uf", ""),
        "cep": dados_cep.get("cep", ""),
    }


# Usage example
if __name__ == "__main__":
    # Configure logging to see retry attempts
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    print("=" * 60)
    print("ViaCEP Library Test")
    print("=" * 60)
    print()
    
    # Test 1: Query valid CEP
    print("Test 1: Query valid CEP (01310-100)")
    try:
        dados = consultar_cep("01310-100")
        print(f"✅ CEP found!")
        print(f"   Street: {dados['logradouro']}")
        print(f"   Neighborhood: {dados['bairro']}")
        print(f"   City: {dados['localidade']}")
        print(f"   State: {dados['uf']}")
        print()
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
    
    # Test 2: Format CEP
    print("Test 2: Format CEP without hyphen")
    cep_formatado = formatar_cep("01310100")
    print(f"✅ '01310100' → '{cep_formatado}'")
    print()
    
    # Test 3: Validate format
    print("Test 3: Validate formats")
    print(f"   '01310-100' valid? {validar_formato_cep('01310-100')}")
    print(f"   '01310100' valid? {validar_formato_cep('01310100')}")
    print(f"   '123' valid? {validar_formato_cep('123')}")
    print(f"   'ABCDEFGH' valid? {validar_formato_cep('ABCDEFGH')}")
    print()
    
    # Test 4: Extract data for Patient
    print("Test 4: Extract data for Patient model")
    try:
        dados = consultar_cep("01310-100")
        endereco = extrair_dados_endereco(dados)
        print(f"✅ Data extracted:")
        print(f"   street: {endereco['street']}")
        print(f"   city: {endereco['city']}")
        print(f"   state: {endereco['state']}")
        print(f"   cep: {endereco['cep']}")
        print()
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
    
    # Test 5: Invalid CEP
    print("Test 5: Query invalid CEP (00000-000)")
    try:
        dados = consultar_cep("00000-000")
        print(f"❌ Should not have found it!")
    except ValueError as e:
        print(f"✅ Expected error caught: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    
    print()
    print("=" * 60)
    print("Tests completed!")
    print("=" * 60)
