import { Navigate, useParams, useSearchParams } from 'react-router-dom'

/**
 * The overseas pages moved into Prices.  /global?m=hk&gen=18 opens /prices?m=hk&gen=18,
 * /global (no market) the market comparison, and /global/<model> that model.
 */
export default function GlobalRedirect() {
  const { slug } = useParams()
  const [params] = useSearchParams()
  const next = new URLSearchParams(params)
  if (!next.get('m')) next.set('m', 'global')
  if (slug) next.set('model', slug)
  return <Navigate to={`/prices?${next.toString()}`} replace />
}
