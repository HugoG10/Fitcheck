"use client";

import { useRouter } from "next/navigation";
import { useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import { compressImage } from "@/lib/compress-image";
import {
  classifyWardrobeItem,
  uploadWardrobeItem,
  type WardrobeItem,
} from "@/services/wardrobe";

type QueueItem = {
  id: string;
  file: File;
  preview: string;
  progress: number;
  status: "ready" | "uploading" | "done" | "error";
  message: string;
  uploaded?: WardrobeItem;
};

export function UploadPanel({
  apiOrigin,
  accessToken,
}: {
  apiOrigin: string;
  accessToken: string;
}) {
  const router = useRouter();
  const inputRef = useRef<HTMLInputElement>(null);
  const cameraRef = useRef<HTMLInputElement>(null);
  const [items, setItems] = useState<QueueItem[]>([]);
  const [dragging, setDragging] = useState(false);

  async function addFiles(fileList: FileList | File[]) {
    const next: QueueItem[] = [];
    for (const file of Array.from(fileList)) {
      try {
        const compressed = await compressImage(file);
        next.push({
          id: `${file.name}-${file.size}-${crypto.randomUUID()}`,
          file: compressed,
          preview: URL.createObjectURL(compressed),
          progress: 0,
          status: "ready",
          message: "",
        });
      } catch (error) {
        next.push({
          id: `${file.name}-${crypto.randomUUID()}`,
          file,
          preview: "",
          progress: 0,
          status: "error",
          message: error instanceof Error ? error.message : "Could not read that image.",
        });
      }
    }
    setItems((current) => [...current, ...next]);
  }

  async function uploadOne(item: QueueItem) {
    setItems((current) =>
      current.map((entry) =>
        entry.id === item.id
          ? { ...entry, status: "uploading", progress: 0, message: "" }
          : entry,
      ),
    );
    try {
      const uploaded = await uploadWardrobeItem(
        apiOrigin,
        accessToken,
        item.file,
        (progress) => {
          setItems((current) =>
            current.map((entry) =>
              entry.id === item.id ? { ...entry, progress } : entry,
            ),
          );
        },
      );
      try {
        await classifyWardrobeItem(apiOrigin, accessToken, uploaded.id);
      } catch (error) {
        setItems((current) =>
          current.map((entry) =>
            entry.id === item.id
              ? {
                  ...entry,
                  status: "done",
                  progress: 100,
                  uploaded,
                  message:
                    error instanceof Error
                      ? error.message
                      : "Saved. Classification can be retried from the item.",
                }
              : entry,
          ),
        );
        router.refresh();
        return;
      }
      setItems((current) =>
        current.map((entry) =>
          entry.id === item.id
            ? { ...entry, status: "done", progress: 100, uploaded }
            : entry,
        ),
      );
      router.refresh();
    } catch (error) {
      setItems((current) =>
        current.map((entry) =>
          entry.id === item.id
            ? {
                ...entry,
                status: "error",
                message: error instanceof Error ? error.message : "Upload failed",
              }
            : entry,
        ),
      );
    }
  }

  async function uploadAll() {
    for (const item of items) {
      if (item.status === "ready" || item.status === "error") {
        await uploadOne(item);
      }
    }
  }

  return (
    <section className="mt-8">
      <div
        className={`border border-dashed px-6 py-10 ${
          dragging ? "border-foreground bg-card" : "border-border bg-card"
        }`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(event) => {
          event.preventDefault();
          setDragging(false);
          void addFiles(event.dataTransfer.files);
        }}
      >
        <p className="text-lg">Add clothing photos</p>
        <p className="mt-2 text-sm text-muted-foreground">
          JPEG, PNG, or WebP. Multiple files are fine. Photos stay private.
        </p>
        <div className="mt-5 flex flex-wrap gap-3">
          <Button type="button" onClick={() => inputRef.current?.click()}>
            Choose photos
          </Button>
          <Button
            type="button"
            variant="ghost"
            onClick={() => cameraRef.current?.click()}
          >
            Take a photo
          </Button>
        </div>
        <input
          ref={inputRef}
          className="sr-only"
          type="file"
          accept="image/jpeg,image/png,image/webp"
          multiple
          onChange={(event) => {
            if (event.target.files) {
              void addFiles(event.target.files);
              event.target.value = "";
            }
          }}
        />
        <input
          ref={cameraRef}
          className="sr-only"
          type="file"
          accept="image/jpeg,image/png,image/webp"
          capture="environment"
          onChange={(event) => {
            if (event.target.files) {
              void addFiles(event.target.files);
              event.target.value = "";
            }
          }}
        />
      </div>

      {items.length > 0 && (
        <ul className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {items.map((item) => (
            <li key={item.id} className="border border-border bg-card p-3">
              {item.preview ? (
                // Local preview of the user's own file before upload.
                // eslint-disable-next-line @next/next/no-img-element
                <img
                  src={item.preview}
                  alt=""
                  className="aspect-[4/5] w-full object-cover"
                />
              ) : (
                <div className="aspect-[4/5] bg-background" />
              )}
              <p className="mt-3 truncate text-sm">{item.file.name}</p>
              {item.status === "uploading" && (
                <p className="mt-1 text-sm text-muted-foreground">
                  Uploading {item.progress}%
                </p>
              )}
              {item.message && (
                <p className="mt-1 text-sm text-muted-foreground">{item.message}</p>
              )}
              {(item.status === "error" || item.status === "ready") && (
                <Button
                  className="mt-3"
                  type="button"
                  variant="ghost"
                  onClick={() => void uploadOne(item)}
                >
                  {item.status === "error" ? "Retry" : "Upload"}
                </Button>
              )}
            </li>
          ))}
        </ul>
      )}

      {items.some((item) => item.status === "ready" || item.status === "error") && (
        <Button className="mt-5" type="button" onClick={() => void uploadAll()}>
          Upload selected photos
        </Button>
      )}
    </section>
  );
}
