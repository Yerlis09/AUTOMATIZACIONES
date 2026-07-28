import { Skeleton, Stack } from "@mui/material";

const EmptyEstimate = () => {
  return (
    <Stack spacing={1}>
      <div className="flex gap-4 w-full">
        <Skeleton
          variant="text"
          sx={{ fontSize: "2rem", width: "100%" }}
          animation={false}
        />
        <Skeleton
          variant="text"
          sx={{ fontSize: "2rem", width: "100%" }}
          animation={false}
        />
        <Skeleton
          variant="text"
          sx={{ fontSize: "2rem", width: "100%" }}
          animation={false}
        />
      </div>
      <div className="flex items-center gap-8">
        <Skeleton variant="circular" width={80} height={80} animation={false} />
        <Skeleton
          variant="rectangular"
          width={210}
          height={60}
          animation={false}
        />
      </div>
      <Skeleton variant="rectangular" width="100%" animation={false}>
        <div style={{ paddingTop: "20%" }} />
      </Skeleton>
    </Stack>
  );
};

export default EmptyEstimate;
