package com.aging.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;

/**
 * 全国老龄化趋势序列点（2008—2025）
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class TrendDTO {

    /** 年份 */
    private Integer year;

    /** 60 岁及以上人口（人） */
    private Long pop60Plus;

    /** 65 岁及以上人口（人） */
    private Long pop65Plus;

    /** 60 岁及以上占比（%） */
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    private BigDecimal pct65Plus;

    /** 老年抚养比（%，年度序列无数据时为 null，前端断点留空） */
    private BigDecimal depOld;

    /** 总抚养比（%，同上） */
    private BigDecimal depTotal;
}