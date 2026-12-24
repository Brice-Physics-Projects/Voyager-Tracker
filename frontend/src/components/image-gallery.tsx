"use client";

import { useEffect, useState } from "react";

import { LoadingState, FailureState } from "@/components/request-state";
import { getImages } from "@/lib/api";
import { classifyRequestError, type RequestFailure } from "@/lib/request-state";
import type {
  SpacecraftId,
  VoyagerImage,
  VoyagerImageResponse,
} from "@/types/api";

interface GalleryState {
  page: number;
  data: VoyagerImageResponse | null;
  loading: boolean;
  failure: RequestFailure | null;
}

const INITIAL_GALLERY_STATE: GalleryState = {
  page: 1,
  data: null,
  loading: true,
  failure: null,
};

function formatDate(value: string | null): string {
  if (!value) return "Date unavailable";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : date.toLocaleDateString(undefined, {
        year: "numeric",
        month: "short",
        day: "numeric",
      });
}

function safeExternalUrl(value: string): string | null {
  try {
    const url = new URL(value);
    return url.protocol === "http:" || url.protocol === "https:"
      ? url.toString()
      : null;
  } catch {
    return null;
  }
}

function ImageCard({ image }: { image: VoyagerImage }) {
  const imageUrl = safeExternalUrl(image.image_url);
  const sourceUrl = safeExternalUrl(image.source_url);
  const thumbnailUrl = image.thumbnail_url
    ? safeExternalUrl(image.thumbnail_url)
    : null;

  return (
    <article className="image-card">
      {thumbnailUrl && imageUrl ? (
        <a
          href={imageUrl}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`Open a larger image of ${image.title}`}
        >
          {/* Use the backend-normalized upstream URL without copying asset files. */}
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            className="image-thumbnail"
            src={thumbnailUrl}
            alt={image.title}
            loading="lazy"
          />
        </a>
      ) : (
        <div className="image-placeholder">Thumbnail unavailable</div>
      )}

      <div className="image-card-body">
        <h3>{image.title}</h3>
        <p>{image.description || "Description unavailable."}</p>
        <dl className="image-metadata">
          <div>
            <dt>Date</dt>
            <dd>{formatDate(image.date_created)}</dd>
          </div>
          <div>
            <dt>Center</dt>
            <dd>{image.center || "Not provided"}</dd>
          </div>
          <div>
            <dt>NASA ID</dt>
            <dd>{image.nasa_id}</dd>
          </div>
          <div>
            <dt>Credit</dt>
            <dd>{image.credit || "Not provided"}</dd>
          </div>
        </dl>
        <div className="image-links">
          {imageUrl && (
            <a href={imageUrl} target="_blank" rel="noopener noreferrer">
              Larger image
            </a>
          )}
          {sourceUrl && (
            <a href={sourceUrl} target="_blank" rel="noopener noreferrer">
              NASA source
            </a>
          )}
        </div>
      </div>
    </article>
  );
}

export function ImageGallery() {
  const [spacecraftId, setSpacecraftId] = useState<SpacecraftId>("voyager-1");
  const [galleries, setGalleries] = useState<
    Record<SpacecraftId, GalleryState>
  >({
    "voyager-1": { ...INITIAL_GALLERY_STATE },
    "voyager-2": { ...INITIAL_GALLERY_STATE },
  });
  const pageSize = 12;
  const current = galleries[spacecraftId];

  useEffect(() => {
    let active = true;

    getImages({ spacecraftId, page: current.page, pageSize })
      .then((data) => {
        if (!active) return;
        setGalleries((previous) => ({
          ...previous,
          [spacecraftId]: {
            page: data.page,
            data,
            loading: false,
            failure: null,
          },
        }));
      })
      .catch((error: unknown) => {
        if (!active) return;
        setGalleries((previous) => ({
          ...previous,
          [spacecraftId]: {
            ...previous[spacecraftId],
            loading: false,
            failure: classifyRequestError(error),
          },
        }));
      });

    return () => {
      active = false;
    };
  }, [spacecraftId, current.page]);

  const changePage = (page: number) => {
    setGalleries((previous) => ({
      ...previous,
      [spacecraftId]: {
        ...previous[spacecraftId],
        page,
        loading: true,
        failure: null,
      },
    }));
  };

  const retry = () => changePage(current.page);
  const selectSpacecraft = (nextSpacecraftId: SpacecraftId) => {
    setGalleries((previous) => ({
      ...previous,
      [nextSpacecraftId]: {
        ...previous[nextSpacecraftId],
        loading: true,
        failure: null,
      },
    }));
    setSpacecraftId(nextSpacecraftId);
  };

  const totalPages =
    current.data && current.data.total_hits > 0
      ? Math.min(
          100,
          Math.ceil(current.data.total_hits / current.data.page_size),
        )
      : 0;

  return (
    <section className="gallery-section" aria-labelledby="gallery-heading">
      <header className="section-header">
        <div>
          <p className="eyebrow">NASA Image and Video Library</p>
          <h2 id="gallery-heading">Image Gallery</h2>
        </div>
        <nav className="view-toggle" aria-label="Gallery spacecraft">
          <button
            type="button"
            aria-pressed={spacecraftId === "voyager-1"}
            onClick={() => selectSpacecraft("voyager-1")}
          >
            Voyager 1
          </button>
          <button
            type="button"
            aria-pressed={spacecraftId === "voyager-2"}
            onClick={() => selectSpacecraft("voyager-2")}
          >
            Voyager 2
          </button>
        </nav>
      </header>

      {current.loading && <LoadingState />}
      {!current.loading && current.failure && (
        <FailureState failure={current.failure} onRetry={retry} />
      )}
      {!current.loading &&
        !current.failure &&
        current.data &&
        current.data.items.length === 0 && (
          <div className="partial-state" role="status">
            <strong>No images found</strong>
            <p>No NASA assets were returned for this spacecraft.</p>
          </div>
        )}
      {!current.loading && current.data && current.data.items.length > 0 && (
        <>
          <p className="gallery-count">
            {current.data.total_hits.toLocaleString()} NASA assets
            <span>
              {" "}
              — page {current.data.page} of {Math.max(1, totalPages)}
            </span>
          </p>
          <div className="image-grid">
            {current.data.items.map((image) => (
              <ImageCard key={image.nasa_id} image={image} />
            ))}
          </div>
          <nav className="gallery-pagination" aria-label="Gallery pagination">
            <button
              type="button"
              disabled={current.page <= 1}
              onClick={() => changePage(current.page - 1)}
            >
              Previous
            </button>
            <span>
              Page {current.page} of {Math.max(1, totalPages)}
            </span>
            <button
              type="button"
              disabled={totalPages === 0 || current.page >= totalPages}
              onClick={() => changePage(current.page + 1)}
            >
              Next
            </button>
          </nav>
        </>
      )}
    </section>
  );
}
