const icons = {
  all: "M4 5h16v14H4z M4 10h16 M10 10v9",
  pending: "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M12 7v5l3 2",
  completed: "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0 M8 12l3 3 5-6",
  plus: "M12 5v14 M5 12h14",
  search: "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0 M15 15l6 6",
  edit: "M13 5H4v15h15v-9 M10 14l1-4 8-8 3 3-8 8z",
  delete: "M3 6h18 M9 6V3h6v3 M6 6l1 15h10l1-15 M10 10v7 M14 10v7",
  layers: "M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5",
  db: "M4 6a8 3 0 1 0 16 0 8 3 0 1 0-16 0 M4 6v12a8 3 0 0 0 16 0V6 M4 12a8 3 0 0 0 16 0",
};
async function api(path, method = "GET", data) {
  const res = await fetch("/api/" + path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  const json = await res.json();
  if (!res.ok)
    throw Error(
      typeof json.detail === "string" ? json.detail : "请检查输入内容和长度",
    );
  return json;
}
const app = Vue.createApp({
  data: () => ({
    names: { all: "全部事项", pending: "待办事项", completed: "已完成" },
    actions: [
      { key: "finish", scope: "pending", label: "全部标为已完成" },
      { key: "reset", scope: "completed", label: "全部改回待办" },
      {
        key: "clearDone",
        scope: "completed",
        label: "删除所有已完成事项",
        remove: true,
      },
      {
        key: "clearPending",
        scope: "pending",
        label: "删除所有待办事项",
        remove: true,
      },
      { key: "clearAll", scope: "all", label: "删除全部事项", remove: true },
    ],
    summary: { all: 0, pending: 0, completed: 0, tags: [] },
    items: [],
    status: "all",
    page: 1,
    total: 0,
    query: "",
    term: "",
    tag: "",
    draft: { title: "", labels: "" },
    pending: {},
    message: "",
    notice: "",
    error: "",
    busy: false,
    loading: true,
    seq: 0,
    size: 7,
    today: new Date().toLocaleDateString("zh-CN", {
      month: "long",
      day: "numeric",
      weekday: "long",
    }),
  }),
  computed: {
    tags() {
      return [
        ...new Set([
          "学习",
          "生活",
          "紧急",
          ...this.summary.tags.map((t) => t.name),
        ]),
      ];
    },
    labels() {
      return [
        ...new Set(
          this.draft.labels
            .split(/[,，]/)
            .map((x) => x.trim())
            .filter(Boolean),
        ),
      ];
    },
    pages() {
      return Math.max(1, Math.ceil(this.total / this.size));
    },
    percent() {
      return this.summary.all
        ? Math.round((100 * this.summary.completed) / this.summary.all)
        : 0;
    },
  },
  mounted() {
    this.refresh();
  },
  methods: {
    count(t) {
      return this.summary.tags.find((x) => x.name === t)?.count || 0;
    },
    color(t) {
      return ["#3276b1", "#38835c", "#c05648", "#815ba8", "#a66b1b"][
        this.tags.indexOf(t) % 5
      ];
    },
    toast(text) {
      this.notice = text;
      clearTimeout(this.timer);
      this.timer = setTimeout(() => (this.notice = ""), 2400);
    },
    view(status) {
      clearTimeout(this.delay);
      this.status = status;
      this.query = this.term = this.tag = "";
      this.page = 1;
      this.load();
    },
    byTag(t) {
      this.tag = this.tag === t ? "" : t;
      this.page = 1;
      this.load();
    },
    queueSearch() {
      clearTimeout(this.delay);
      this.delay = setTimeout(this.search, 260);
    },
    search() {
      clearTimeout(this.delay);
      this.term = this.query.trim();
      this.page = 1;
      this.load();
    },
    async refresh() {
      try {
        this.summary = await api("summary");
        await this.load();
      } catch (e) {
        this.error = e.message;
      }
    },
    async load() {
      const seq = ++this.seq;
      this.loading = true;
      this.error = "";
      try {
        let result;
        if (/^#\d+$/.test(this.term)) {
          const row = await api("todos/" + this.term.slice(1));
          const ok =
            (!this.tag || row.tags.includes(this.tag)) &&
            (this.status === "all" ||
              row.completed === (this.status === "completed"));
          result = { items: ok ? [row] : [], total: ok ? 1 : 0 };
        } else {
          const params = new URLSearchParams({
            status: this.status,
            q: this.term,
            tag: this.tag,
            page: this.page,
            page_size: this.size,
          });
          result = await api("todos?" + params);
        }
        if (seq !== this.seq) return;
        this.total = result.total;
        if (this.page > this.pages) {
          this.page = this.pages;
          return this.load();
        }
        this.items = result.items;
      } catch (e) {
        if (seq !== this.seq) return;
        this.items = [];
        this.total = 0;
        if (e.message !== "事项不存在或已删除") this.error = e.message;
      } finally {
        if (seq === this.seq) this.loading = false;
      }
    },
    edit(row) {
      this.message = "";
      this.draft = {
        id: row?.id,
        title: row?.title || "",
        labels: row ? row.tags.join("，") : this.tag,
      };
      this.$refs.editor.showModal();
      this.$nextTick(() => this.$refs.title.focus());
    },
    pick(t) {
      this.draft.labels = (
        this.labels.includes(t)
          ? this.labels.filter((v) => v !== t)
          : [...this.labels, t]
      ).join("，");
    },
    async save() {
      if (this.busy) return;
      if (this.labels.length > 8 || this.labels.some((t) => t.length > 20)) {
        this.message = "最多 8 个标签，每个不超过 20 字";
        return;
      }
      this.busy = true;
      const id = this.draft.id;
      try {
        await api(id ? "todos/" + id : "todos", id ? "PATCH" : "POST", {
          title: this.draft.title.trim(),
          tags: this.labels,
        });
        this.$refs.editor.close();
        if (!id) {
          clearTimeout(this.delay);
          this.page = 1;
          this.term = this.query = this.tag = "";
          this.status = "all";
        }
        await this.refresh();
        this.toast(id ? "修改已保存" : "已添加事项");
      } catch (e) {
        this.message = e.message;
      } finally {
        this.busy = false;
      }
    },
    async toggle(row, event) {
      const box = event.target;
      box.disabled = true;
      try {
        await api("todos/" + row.id, "PATCH", { completed: !row.completed });
        await this.refresh();
      } catch (e) {
        box.checked = row.completed;
        this.toast(e.message);
      } finally {
        box.disabled = false;
      }
    },
    confirmAction(key, row) {
      this.$refs.bulk.close();
      const action = this.actions.find((a) => a.key === key);
      this.pending = row
        ? { id: row.id, label: "删除这条事项？", note: row.title, remove: true }
        : {
            ...action,
            note:
              "将影响所有页共 " +
              this.summary[action.scope] +
              " 条事项，忽略当前筛选。",
          };
      this.$refs.confirm.showModal();
    },
    async applyAction() {
      const a = this.pending;
      this.busy = true;
      try {
        const result = a.remove
          ? await api(
              a.id ? "todos/" + a.id : "todos?status=" + a.scope,
              "DELETE",
            )
          : await api("todos", "PATCH", { completed: a.key === "finish" });
        this.$refs.confirm.close();
        await this.refresh();
        this.toast("已处理 " + result.affected + " 条事项");
      } catch (e) {
        this.toast(e.message);
        this.$refs.confirm.close();
      } finally {
        this.busy = false;
      }
    },
  },
});
app.component("icon", {
  props: ["name"],
  setup: () => ({ icons }),
  template:
    '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path :d="icons[name]"/></svg>',
});
app.mount("#app");
