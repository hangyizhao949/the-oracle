import { useState, type ReactNode } from "react";

import { getArtwork } from "../../data/artworkManifest";

type ArtworkLayerProps = {
  assetId: string;
  children?: ReactNode;
  className?: string;
  alt?: string;
};

export function ArtworkLayer({ assetId, children, className = "", alt = "" }: ArtworkLayerProps) {
  const asset = getArtwork(assetId);
  const [failed, setFailed] = useState(false);
  const showImage = Boolean(asset.path) && !failed;

  return (
    <div
      className={`artwork-layer ${className}`}
      data-artwork-id={asset.id}
      data-artwork-status={asset.status}
      data-artwork-provenance={asset.provenance}
      data-focal-desktop={asset.desktopFocalPoint}
      data-focal-mobile={asset.mobileFocalPoint}
      data-testid="artwork-layer"
    >
      {showImage && (
        <picture className="artwork-layer__picture">
          {asset.mobilePath && <source media="(max-width: 760px)" srcSet={asset.mobilePath} />}
          <img alt={alt} className="artwork-layer__image" onError={() => setFailed(true)} src={asset.path ?? undefined} />
        </picture>
      )}
      {!showImage && <div aria-hidden="true" className="artwork-layer__fallback">{children}</div>}
      <div aria-hidden="true" className="artwork-layer__veil" />
    </div>
  );
}
