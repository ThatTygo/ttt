<script setup>
import { onMounted, ref } from 'vue'
import { api } from '../api'
import { auth } from '../auth'
import { formatDate } from '../format'
import UserAvatar from '../components/UserAvatar.vue'

const isAdmin = auth.can('admin')
const members = ref([])
const editing = ref(null) // null = dicht, { id? , name, appointed_on, reason }
const photo = ref(null) // gekozen bestand bij opslaan
const error = ref('')
const busy = ref(false)

async function load() {
  members.value = await api('/ereleden')
}
onMounted(load)

function open(member) {
  error.value = ''
  photo.value = null
  editing.value = member
    ? { id: member.id, name: member.name, appointed_on: member.appointed_on || '', reason: member.reason, photo_url: member.photo_url }
    : { name: '', appointed_on: '', reason: '' }
}

function pickPhoto(event) {
  const file = event.target.files[0]
  if (file && file.size > 8 * 1024 * 1024) {
    error.value = 'De foto is te groot (maximaal 8 MB).'
    event.target.value = ''
    return
  }
  photo.value = file || null
}

async function save() {
  error.value = ''
  busy.value = true
  const { id, name, appointed_on, reason } = editing.value
  const body = { name, appointed_on: appointed_on || null, reason }
  try {
    const saved = id
      ? await api(`/ereleden/${id}`, { method: 'PUT', body })
      : await api('/ereleden', { method: 'POST', body })
    if (photo.value) await api(`/ereleden/${saved.id}/foto`, { method: 'PUT', body: photo.value })
    editing.value = null
    await load()
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}

async function removePhoto() {
  if (!confirm('De foto van dit erelid verwijderen?')) return
  await api(`/ereleden/${editing.value.id}/foto`, { method: 'DELETE' })
  editing.value.photo_url = null
  await load()
}

async function remove() {
  if (!confirm(`${editing.value.name} van de ereledenlijst halen? Dit kan niet ongedaan worden gemaakt.`)) return
  await api(`/ereleden/${editing.value.id}`, { method: 'DELETE' })
  editing.value = null
  await load()
}
</script>

<template>
  <div class="wrap page">
    <div class="row spread top">
      <div>
        <span class="eyebrow">Alleen zichtbaar voor ingelogde leden</span>
        <h1>Ereleden</h1>
        <p class="lead">Wie heeft er voor de TTT zoveel betekend dat hij of zij voorgoed op de lijst staat.</p>
      </div>
      <button v-if="isAdmin && !editing" class="btn signal" @click="open(null)">+ Erelid toevoegen</button>
    </div>

    <form v-if="editing" class="card editor" @submit.prevent="save">
      <h3>{{ editing.id ? `${editing.name} bewerken` : 'Nieuw erelid' }}</h3>
      <div v-if="error" class="notice error">{{ error }}</div>
      <div class="grid-2">
        <label class="field"><span>Naam</span><input v-model="editing.name" required maxlength="80" /></label>
        <label class="field"><span>Benoemd op</span><input v-model="editing.appointed_on" type="date" /></label>
      </div>
      <label class="field">
        <span>Waarom erelid?</span>
        <textarea v-model="editing.reason" rows="4" required maxlength="3000" placeholder="Bijv. plakte de eerste sticker op de muur." />
      </label>
      <div class="field">
        <span class="label">Foto (optioneel)</span>
        <div class="row">
          <input type="file" accept="image/jpeg,image/png,image/webp,image/gif" @change="pickPhoto" />
          <button v-if="editing.photo_url" type="button" class="btn sm ghost" @click="removePhoto">Huidige foto verwijderen</button>
        </div>
        <small>JPG, PNG, WebP of GIF, maximaal 8 MB. Wordt vierkant bijgesneden; locatiegegevens worden verwijderd.</small>
      </div>
      <div class="row">
        <button class="btn signal" :disabled="busy">{{ busy ? 'Opslaan…' : 'Opslaan' }}</button>
        <button type="button" class="btn ghost" @click="editing = null">Annuleren</button>
        <button v-if="editing.id" type="button" class="btn danger push" @click="remove">Verwijderen</button>
      </div>
    </form>

    <p v-if="!members.length" class="card muted">
      Nog geen ereleden. <template v-if="isAdmin">Voeg de eerste toe.</template>
    </p>

    <div class="grid">
      <article v-for="m in members" :key="m.id" class="card honor">
        <UserAvatar :user="{ id: m.id, name: m.name, avatar_url: m.photo_url }" :size="120" />
        <h2>{{ m.name }}</h2>
        <p v-if="m.appointed_on" class="small muted">Erelid sinds {{ formatDate(m.appointed_on) }}</p>
        <p class="reason">{{ m.reason }}</p>
        <button v-if="isAdmin" class="btn sm ghost" @click="open(m)">Bewerken</button>
      </article>
    </div>
  </div>
</template>

<style scoped>
.top { align-items: end; margin-bottom: 24px; }
.editor { margin-bottom: 24px; }
.label { font-size: 0.85rem; font-weight: 600; color: var(--ink-soft); }
.push { margin-left: auto; }
.grid { display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); }
.honor { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 6px; border-top: 4px solid var(--signal); }
.honor h2 { margin: 10px 0 0; font-size: 1.9rem; overflow-wrap: anywhere; }
.honor p { margin: 0; }
.reason { white-space: pre-line; font-family: var(--serif); font-size: 1.05rem; color: var(--ink-soft); overflow-wrap: anywhere; flex: 1; margin-bottom: 8px !important; }
</style>
