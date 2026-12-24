import { Component, type ReactNode } from 'react'
import { api } from './api'
import { Button } from './ui'

export default class ErrorBoundary extends Component<{ children: ReactNode }> {
  state = { failed: false, resetting: false, message: '' }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  async resetCatalog() {
    this.setState({ resetting: true, message: '' })
    try {
      await api.resetCatalog()
      window.location.reload()
    } catch (error) {
      this.setState({ resetting: false, message: error instanceof Error ? error.message : String(error) })
    }
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <main className="mx-auto max-w-md space-y-4 p-12">
        <h1 className="text-xl font-semibold">Something went wrong</h1>
        <div className="flex flex-wrap gap-2">
          <Button disabled={this.state.resetting} onClick={() => this.resetCatalog()}>Use the built-in list and reload</Button>
          <Button variant="ghost" onClick={() => window.location.reload()}>Reload</Button>
        </div>
        {this.state.message && <p role="alert" className="text-sm text-muted">{this.state.message}</p>}
      </main>
    )
  }
}
