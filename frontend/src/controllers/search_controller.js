import { Controller } from "@hotwired/stimulus";

const TYPING_PAUSE = 300; // ms
const SETTLED = 1500; // ms without typing before a search with no results is counted

export default class extends Controller {
  static targets = [ "input", "results" ];
  static values = {
    url: String,
    categoriesUrl: String,
    source: String
  };

  connect() {
    this.requestId = 0;
    this.styleResults();
    this.hideResults();
    this.onClickOutside = event => {
      if (!this.element.contains(event.target)) this.hideResults();
    };
    this.onKeyDown = event => {
      if (event.key === 'Escape') this.hideResults();
    };
    document.addEventListener('click', this.onClickOutside);
    document.addEventListener('keydown', this.onKeyDown);
  }

  disconnect() {
    clearTimeout(this.typingTimer);
    clearTimeout(this.settledTimer);
    document.removeEventListener('click', this.onClickOutside);
    document.removeEventListener('keydown', this.onKeyDown);
  }

  // Runs while the visitor types.
  search() {
    clearTimeout(this.typingTimer);
    clearTimeout(this.settledTimer);
    this.typingTimer = setTimeout(() => this.update(), TYPING_PAUSE);
  }

  // Runs on Enter and on the search button. Opens the page only when the food is clear, otherwise shows the list.
  async submit(event) {
    event.preventDefault();
    clearTimeout(this.typingTimer);
    const foods = await this.update();
    if (!foods || foods.length === 0) return;

    const onlyMatch = foods.length === 1 && foods[0].match === 'name';
    if (foods[0].match === 'exact' || onlyMatch) {
      this.captureOpen(foods[0], 0, 'submit');
      window.location.href = this.pageUrl(foods[0]);
    }
  }

  // Returns the foods, or null if there was nothing to show or a newer search replaced this one.
  async update() {
    clearTimeout(this.settledTimer);
    const id = ++this.requestId;
    const query = this.inputTarget.value.trim();
    if (query.length < 3) {
      this.hideResults();
      return null;
    }

    let foods;
    try {
      const response = await fetch(`${this.urlValue}?query=${encodeURIComponent(query)}`);
      if (!response.ok) throw new Error(`Search returned ${response.status}`);
      foods = await response.json();
    } catch (error) {
      console.error('Error:', error);
      if (id === this.requestId) this.showMessage('Search is not working right now. Please try again.');
      return null;
    }
    if (id !== this.requestId) return null;

    this.showFoods(query, foods);
    this.countSearch(foods);
    return foods;
  }

  showFoods(query, foods) {
    if (foods.length === 0) {
      this.showMessage(`We have no page for “${query}”. Try a shorter name.`);
      return;
    }

    const list = document.createElement('ul');
    list.className = 'p-0 m-0 list-none';
    foods.forEach((food, position) => {
      const link = document.createElement('a');
      link.href = this.pageUrl(food);
      link.className = 'block px-4 py-3 text-gray-700 hover:bg-gray-100 hover:text-gray-900';
      link.textContent = food.name;
      link.addEventListener('click', () => this.captureOpen(food, position, 'click'));
      const item = document.createElement('li');
      item.append(link);
      list.append(item);
    });

    if (foods[0].match === 'text') {
      this.resultsTarget.replaceChildren(this.note(`We have no page for “${query}”. These pages mention it:`), list);
    } else {
      this.resultsTarget.replaceChildren(list);
    }
    this.resultsTarget.style.display = 'block';
  }

  showMessage(text) {
    const note = this.note(`${text} `);
    const link = document.createElement('a');
    link.href = this.categoriesUrlValue;
    link.className = 'text-blue-600 underline';
    link.textContent = 'Browse by category';
    note.append(link);
    this.resultsTarget.replaceChildren(note);
    this.resultsTarget.style.display = 'block';
  }

  note(text) {
    const note = document.createElement('p');
    note.className = 'px-4 py-3 text-gray-600';
    note.textContent = text;
    return note;
  }

  pageUrl(food) {
    return `/${encodeURIComponent(food.slug)}`;
  }

  hideResults() {
    this.resultsTarget.style.display = 'none';
  }

  // What people type is never sent to analytics, only which food page they opened or that nothing was found.
  countSearch(foods) {
    if (!this.counted) {
      this.counted = true;
      this.capture('food_search_used', {});
    }
    if (foods.length === 0 || foods[0].match === 'text') {
      this.settledTimer = setTimeout(() => {
        this.capture('food_search_no_page', { mentions: foods.length });
      }, SETTLED);
    }
  }

  captureOpen(food, position, method) {
    this.capture('food_search_opened', { food: food.slug, match: food.match, position, method });
  }

  capture(event, properties) {
    if (window.posthog && window.posthog.capture) {
      window.posthog.capture(event, { source: this.sourceValue, ...properties });
    }
  }

  styleResults() {
    Object.assign(this.resultsTarget.style, {
      position: 'absolute',
      zIndex: '1000',
      backgroundColor: 'white',
      border: '1px solid #e5e7eb',
      borderRadius: '0.375rem',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)',
      maxHeight: '300px',
      overflowY: 'auto',
      width: '100%',
      marginTop: '0.25rem',
    });
  }
}
