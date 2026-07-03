import { describe, it, expect } from 'vitest'
import router from '@/router'

describe('router', () => {
  it('defines expected routes', () => {
    const routeNames = router.getRoutes().map(route => route.name)
    expect(routeNames).toContain('ContactList')
    expect(routeNames).toContain('ContactAdd')
    expect(routeNames).toContain('ContactEdit')
    expect(routeNames).toContain('NotFound')
  })

  it('resolves contact list route', () => {
    const route = router.resolve('/')
    expect(route.name).toBe('ContactList')
  })

  it('resolves edit route with id param', () => {
    const route = router.resolve('/edit/42')
    expect(route.name).toBe('ContactEdit')
    expect(route.params.id).toBe('42')
  })

  it('resolves unknown routes to NotFound', () => {
    const route = router.resolve('/does-not-exist')
    expect(route.name).toBe('NotFound')
  })
})
