import { useState, type FormEvent } from 'react'
import { XMarkIcon } from '@heroicons/react/24/outline'
import { z } from 'zod'

import { Button } from '@/shared/ui/Button'
import { Input } from '@/shared/ui/Input'

const listaFavoritos = z.array(z.object({ nome: z.string(), parametros: z.string() }))

function lerFavoritos(chave: string) {
  const dados = localStorage.getItem(chave)
  return dados ? listaFavoritos.parse(JSON.parse(dados)) : []
}

type Props = {
  usuarioId: string
  parametros: string
  aplicar: (parametros: string) => void
}

export function FiltrosFavoritos({ usuarioId, parametros, aplicar }: Props) {
  const chave = `easecom.pedidos.favoritos.${usuarioId}`
  const [favoritos, setFavoritos] = useState(() => {
    try {
      return lerFavoritos(chave)
    } catch {
      return []
    }
  })
  const [nome, setNome] = useState('')
  const [erro, setErro] = useState('')

  function gravar(lista: typeof favoritos) {
    localStorage.setItem(chave, JSON.stringify(lista))
    setFavoritos(lista)
    setErro('')
  }

  function salvar(evento: FormEvent) {
    evento.preventDefault()
    const titulo = nome.trim()
    if (!titulo) return
    try {
      const atuais = lerFavoritos(chave)
      if (
        atuais.some((f) => f.nome.localeCompare(titulo, 'pt-BR', { sensitivity: 'accent' }) === 0)
      ) {
        setErro('Já existe um favorito com esse nome. Escolha outro.')
        return
      }
      gravar([...atuais, { nome: titulo, parametros }])
      setNome('')
    } catch {
      setErro('Não foi possível salvar o favorito neste navegador.')
    }
  }

  function remover(titulo: string) {
    try {
      gravar(lerFavoritos(chave).filter((f) => f.nome !== titulo))
    } catch {
      setErro('Não foi possível remover o favorito neste navegador.')
    }
  }

  return (
    <section aria-label="Filtros favoritos" className="space-y-2 border-t border-border pt-3">
      <form className="flex flex-wrap items-center gap-2" onSubmit={salvar}>
        <label className="text-sm font-medium text-[#00305c]" htmlFor="nome-favorito">
          Filtros favoritos
        </label>
        <Input
          aria-label="Nome do favorito"
          className="h-9 w-full sm:w-56"
          id="nome-favorito"
          maxLength={80}
          onChange={(e) => {
            setNome(e.target.value)
            setErro('')
          }}
          placeholder="Nome do favorito"
          value={nome}
        />
        <Button disabled={!nome.trim()} size="sm" type="submit" variant="outline">
          Salvar filtros atuais
        </Button>
      </form>
      {erro && (
        <p className="text-sm text-red-700" role="alert">
          {erro}
        </p>
      )}
      {favoritos.length > 0 && (
        <ul className="flex flex-wrap gap-2">
          {favoritos.map((favorito) => (
            <li
              key={favorito.nome}
              className="inline-flex max-w-full items-center rounded-md border border-border"
            >
              <button
                type="button"
                className="break-words px-3 py-1 text-left text-sm text-[#005DAA] hover:underline"
                onClick={() => aplicar(favorito.parametros)}
              >
                {favorito.nome}
              </button>
              <button
                type="button"
                aria-label={`Remover favorito ${favorito.nome}`}
                className="rounded p-1 hover:bg-muted"
                onClick={() => remover(favorito.nome)}
              >
                <XMarkIcon className="h-4 w-4" />
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}
