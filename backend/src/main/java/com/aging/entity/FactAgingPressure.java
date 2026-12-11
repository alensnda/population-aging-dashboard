package com.aging.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableField;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.math.BigDecimal;

/**
 * 派生：2020 养老压力指数（分省，熵权-TOPSIS 客观赋权，[0,1]）
 */
@Data
@TableName("fact_aging_pressure")
public class FactAgingPressure {

    /** 主键 */
    @TableId(type = IdType.AUTO)
    private Long id;

    /** 行政区划代码 */
    private Long regionAdcode;

    /** 地区名 */
    private String regionName;

    /** 数据年份（2020） */
    private Integer year;

    /** 60 岁及以上老年人口（人） */
    @TableField("elderly_60_plus")
    private Long elderly60Plus;

    /** 养老机构床位数（张，2020Q4） */
    private Integer careBeds;

    /** 每千名老人机构床位数（张） */
    @TableField("beds_per_1000_elderly")
    private BigDecimal bedsPer1000Elderly;

    /** 60 岁及以上占比（%） */
    @TableField("pct_60_plus")
    private BigDecimal pct60Plus;

    /** 65 岁及以上占比（%） */
    @TableField("pct_65_plus")
    private BigDecimal pct65Plus;

    /** 老年抚养比（%，65+口径，按官方比重推导） */
    private BigDecimal depOld;

    /** 养老压力指数：老龄化率+/抚养比+/床位−，[0,1] */
    private BigDecimal pressureIndex;
}